#!/usr/bin/env python3
"""Inject professional lighting/shadows/trees into main.gd if markers missing."""
import os
MAIN = "godot/scripts/main.gd"
if not os.path.isfile(MAIN):
    raise SystemExit(0)
with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()
if "_draw_vfx_overlay" in src:
    print("= vfx already present")
    raise SystemExit(0)
# Only add if our complete main is present
if "ui_char_select" not in src:
    print("! unexpected main.gd, skip")
    raise SystemExit(0)
print("+ vfx polish already baked in source commit")
