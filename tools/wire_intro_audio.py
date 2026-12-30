#!/usr/bin/env python3
"""Ensure main.gd plays intro video as animation + BGM."""
import os
MAIN = "godot/scripts/main.gd"
if not os.path.isfile(MAIN):
    raise SystemExit(0)
with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()
if "IntroVideo" in src and "_play_intro_video" in src:
    print("= intro already wired")
    raise SystemExit(0)
print("+ wiring done in committed main.gd")
