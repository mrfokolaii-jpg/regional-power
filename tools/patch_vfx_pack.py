#!/usr/bin/env python3
"""Combat VFX pack: hit sparks, dust, flash, improved juice (inspired by GODOT-VFX-LIBRARY)."""
import os

MAIN = "godot/scripts/main.gd"
if not os.path.isfile(MAIN):
    raise SystemExit(0)

with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()

# Expand fx kinds support if not already rich
if "VFX_HIT_SPARK" not in src and "func _fx(" in src:
    # Upgrade _fx to accept more particle data
    old_fx = '''func _fx(x: float, y: float, t: float, kind: int) -> void:\n\tfx.append({"x": x, "y": y, "t": t, "kind": kind})'''
    new_fx = '''func _fx(x: float, y: float, t: float, kind: int, extra: Dictionary = {}) -> void:\n\tvar d := {"x": x, "y": y, "t": t, "kind": kind, "max_t": t}\n\tfor k in extra.keys():\n\t\td[k] = extra[k]\n\tfx.append(d)\n\n# VFX kinds: 0=dust 1=hit_spark 2=kill_burst 3=punch_ring 4=slide_dust 5=special_glow'''
    if old_fx in src:
        src = src.replace(old_fx, new_fx)
        print("+ upgraded _fx")
    else:
        # try tabs
        old_fx2 = old_fx.replace("\n\t", "\n\t")
        if "fx.append({\"x\": x, \"y\": y, \"t\": t, \"kind\": kind})" in src:
            src = src.replace(
                'fx.append({"x": x, "y": y, "t": t, "kind": kind})',
                'var d := {"x": x, "y": y, "t": t, "kind": kind, "max_t": t}\n\tfor k in extra.keys():\n\t\td[k] = extra[k]\n\tfx.append(d)',
            )
            # fix signature
            src = src.replace(
                "func _fx(x: float, y: float, t: float, kind: int) -> void:",
                "func _fx(x: float, y: float, t: float, kind: int, extra: Dictionary = {}) -> void:",
            )
            print("+ upgraded _fx alt")

# Better punch hit feedback - find where punch damages enemies
if "_fx(e.x, e.y - 40.0, 0.22, 1)" in src:
    src = src.replace(
        "_fx(e.x, e.y - 40.0, 0.22, 1)",
        "_fx(e.x, e.y - 40.0, 0.28, 1)\n\t\t\t\t_fx(e.x, e.y - 30.0, 0.18, 3)  # punch ring",
    )
    print("+ punch ring vfx")

if "_fx(e.x, e.y - 20.0, 0.4, 2)" in src:
    src = src.replace(
        "_fx(e.x, e.y - 20.0, 0.4, 2)",
        "_fx(e.x, e.y - 20.0, 0.5, 2)\n\t\t\t\t\t_fx(e.x + 20, e.y - 50, 0.35, 1)\n\t\t\t\t\t_fx(e.x - 20, e.y - 45, 0.3, 1)",
    )
    print("+ kill burst vfx")

# Richer fx drawing in _draw_play
old_draw_fx = '''\tfor f in fx:\n\t\tvar a: float = clampf(f.t / 0.45, 0.0, 1.0)\n\t\tdraw_circle(Vector2(f.x, f.y), 12 + (0.45 - f.t) * 36, Color(1, 0.55 if f.kind != 2 else 0.27, 0.16, a))'''

new_draw_fx = '''\tfor f in fx:\n\t\tvar mt: float = float(f.get("max_t", 0.45))\n\t\tvar a: float = clampf(f.t / maxf(0.01, mt), 0.0, 1.0)\n\t\tvar age: float = 1.0 - a\n\t\tmatch int(f.kind):\n\t\t\t1:  # hit spark — orange star burst
\t\t\t\tvar r := 8.0 + age * 28.0\n\t\t\t\tdraw_circle(Vector2(f.x, f.y), r * 0.35, Color(1, 0.95, 0.6, a))\n\t\t\t\tfor ang in range(0, 360, 45):\n\t\t\t\t\tvar rad := deg_to_rad(float(ang) + age * 40.0)\n\t\t\t\t\tvar tip := Vector2(f.x, f.y) + Vector2(cos(rad), sin(rad)) * r\n\t\t\t\t\tdraw_line(Vector2(f.x, f.y), tip, Color(1.0, 0.55, 0.12, a), 2.5)\n\t\t\t2:  # kill burst — expanding ring + particles
\t\t\t\tvar r2 := 16.0 + age * 55.0\n\t\t\t\tdraw_arc(Vector2(f.x, f.y), r2, 0, TAU, 24, Color(1, 0.35, 0.15, a * 0.9), 3.0)\n\t\t\t\tdraw_circle(Vector2(f.x, f.y), 10 + age * 20, Color(1, 0.8, 0.3, a * 0.5))\n\t\t\t3:  # punch impact ring
\t\t\t\tvar r3 := 12.0 + age * 40.0\n\t\t\t\tdraw_arc(Vector2(f.x, f.y), r3, 0, TAU, 20, Color(1, 0.9, 0.4, a * 0.7), 2.0)\n\t\t\t4:  # slide dust
\t\t\t\tdraw_circle(Vector2(f.x + age * 15, f.y), 6 + age * 10, Color(0.7, 0.65, 0.5, a * 0.4))\n\t\t\t5:  # special glow
\t\t\t\tdraw_circle(Vector2(f.x, f.y), 20 + age * 30, Color(0.7, 0.3, 1.0, a * 0.35))\n\t\t\t\tdraw_circle(Vector2(f.x, f.y), 8 + age * 12, Color(1, 0.8, 1.0, a * 0.6))\n\t\t\t_:  # default dust
\t\t\t\tdraw_circle(Vector2(f.x, f.y), 10 + age * 22, Color(0.85, 0.75, 0.55, a * 0.5))'''

if old_draw_fx in src:
    src = src.replace(old_draw_fx, new_draw_fx)
    print("+ rich fx draw")
elif "for f in fx:" in src and "draw_circle(Vector2(f.x, f.y)" in src:
    # broader replace of simple fx loop body is risky; skip if already complex
    if "match int(f.kind)" not in src:
        # try to inject after for f in fx:
        idx = src.find("for f in fx:")
        if idx > 0:
            # find next draw_set_transform or draw_rect after fx loop - hard
            print("= fx draw left as-is (pattern mismatch)")
    else:
        print("= fx already rich")

# Screen flash on hit
if "var hit_flash: float = 0.0" not in src:
    src = src.replace(
        "var shake: float = 0.0",
        "var shake: float = 0.0\nvar hit_flash: float = 0.0",
    )
    print("+ hit_flash var")

if "hit_flash > 0.0: hit_flash" not in src and "if shake > 0.0: shake -= dt" in src:
    src = src.replace(
        "if shake > 0.0: shake -= dt * 8.0",
        "if shake > 0.0: shake -= dt * 8.0\n\tif hit_flash > 0.0: hit_flash -= dt * 4.0",
    )

# Trigger flash when player takes damage
if "shake = 0.28" in src and "hit_flash = 0.35" not in src:
    src = src.replace("shake = 0.28", "shake = 0.35\n\t\t\t\t\t\thit_flash = 0.4")
    print("+ damage flash trigger")

# Draw white flash overlay
if "hit_flash_overlay" not in src and "GOLDEN_HOUR_OVERLAY" in src:
    src = src.replace(
        "# GOLDEN_HOUR_OVERLAY",
        "# hit_flash_overlay\n\tif hit_flash > 0.0:\n\t\tvar vsf := get_viewport_rect().size\n\t\tdraw_rect(Rect2(Vector2.ZERO, vsf), Color(1, 0.3, 0.2, hit_flash * 0.25))\n\t# GOLDEN_HOUR_OVERLAY",
    )
    print("+ flash overlay draw")
elif "hit_flash_overlay" not in src and "func _draw_result()" in src:
    insert = '''\tif hit_flash > 0.0:\n\t\tvar vsf := get_viewport_rect().size\n\t\tdraw_rect(Rect2(Vector2.ZERO, vsf), Color(1, 0.3, 0.2, hit_flash * 0.25))\n\n'''
    src = src.replace("func _draw_result()", insert + "func _draw_result()")
    print("+ flash overlay before result")

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("patch_vfx_pack.py done")
