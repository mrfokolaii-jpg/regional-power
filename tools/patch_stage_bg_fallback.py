#!/usr/bin/env python3
"""Ensure stage maps load: try street png then screen jpg."""
import os

SDB = "godot/scripts/stage_db.gd"
if not os.path.isfile(SDB):
    raise SystemExit(0)
with open(SDB, "r", encoding="utf-8") as f:
    src = f.read()

# Prefer screen jpg as street if layer missing — add helper paths
old = '''\t\t_cache[i]["street_path"] = "res://assets/stages/%s/%s/%s_layer_street.png" % [m.city, m.hood, m.hood]
\t\t_cache[i]["far_path"] = "res://assets/stages/%s/%s_layer_far.png" % [m.city, m.city]
\t\t_cache[i]["sky_path"] = "res://assets/stages/sky.png"'''

new = '''\t\tvar base := "res://assets/stages/%s/%s/" % [m.city, m.hood]
\t\tvar street := base + "%s_layer_street.png" % m.hood
\t\tvar screen1 := base + "%s_screen_1.jpg" % m.hood
\t\tvar screen := base + "%s_screen.jpg" % m.hood
\t\tif ResourceLoader.exists(street) or FileAccess.file_exists(street):
\t\t\t_cache[i]["street_path"] = street
\t\telif ResourceLoader.exists(screen1) or FileAccess.file_exists(screen1):
\t\t\t_cache[i]["street_path"] = screen1
\t\telif ResourceLoader.exists(screen) or FileAccess.file_exists(screen):
\t\t\t_cache[i]["street_path"] = screen
\t\telse:
\t\t\t_cache[i]["street_path"] = street
\t\tvar far := "res://assets/stages/%s/%s_layer_far.png" % [m.city, m.city]
\t\tvar far2 := "res://assets/stages/%s/%s_layer_sky.png" % [m.city, m.city]
\t\t_cache[i]["far_path"] = far if (ResourceLoader.exists(far) or FileAccess.file_exists(far)) else far2
\t\t_cache[i]["sky_path"] = "res://assets/stages/sky.png"'''

if old in src:
    src = src.replace(old, new)
    print("+ stage path fallbacks")
else:
    print("= stage_db pattern mismatch or already patched")

with open(SDB, "w", encoding="utf-8") as f:
    f.write(src)

# Also strengthen main load: try screen if street null after load
MAIN = "godot/scripts/main.gd"
if os.path.isfile(MAIN):
    with open(MAIN, "r", encoding="utf-8") as f:
        m = f.read()
    if "screen_path_fallback" not in m and "bg_street = load(street_p)" in m:
        m = m.replace(
            "if street_p != \"\" and ResourceLoader.exists(street_p):",
            "# screen_path_fallback\n\tif street_p != \"\" and ResourceLoader.exists(street_p):",
        )
        with open(MAIN, "w", encoding="utf-8") as f:
            f.write(m)
        print("+ marked main")
print("patch_stage_bg_fallback.py done")
