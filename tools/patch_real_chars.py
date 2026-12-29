#!/usr/bin/env python3
"""Force main.gd to load real photos from sprites folders + UI images."""
import os, re

MAIN = "godot/scripts/main.gd"
if not os.path.isfile(MAIN):
    raise SystemExit("no main.gd")

with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()

# Replace weak character loader with multi-path loader
old_load = '''func _load_char_textures() -> void:
\tif char_loaded:
\t\treturn
\tchar_tex = [null, null, null, null]
\tvar paths := [
\t\t"res://assets/characters/iran.png",
\t\t"res://assets/characters/russia.png",
\t\t"res://assets/characters/china.png",
\t\t"res://assets/characters/korea.png",
\t]
\tfor i in range(4):
\t\tif ResourceLoader.exists(paths[i]):
\t\t\tchar_tex[i] = load(paths[i]) as Texture2D
\tchar_loaded = true'''

new_load = '''func _load_char_textures() -> void:
\tif char_loaded:
\t\treturn
\tchar_tex = [null, null, null, null]
\t# Try many real paths (CI renames + phone uploads)
\tvar candidates := [
\t\t["res://assets/characters/iran.png", "res://assets/characters/iran.jpg", "res://assets/sprites/iran/walk.jpg", "res://assets/sprites/iran/special.jpg"],
\t\t["res://assets/characters/russia.png", "res://assets/characters/russia.jpg", "res://assets/sprites/russia/walk.jpg", "res://assets/sprites/russia/special.jpg"],
\t\t["res://assets/characters/china.png", "res://assets/characters/china.jpg", "res://assets/sprites/china/walk.jpg", "res://assets/sprites/china/special.jpg"],
\t\t["res://assets/characters/korea.png", "res://assets/characters/korea.jpg", "res://assets/sprites/korea/walk.jpg", "res://assets/sprites/korea/special.jpg"],
\t]
\tfor i in range(4):
\t\tfor p in candidates[i]:
\t\t\tif ResourceLoader.exists(p):
\t\t\t\tvar t = load(p)
\t\t\t\tif t != null:
\t\t\t\t\tchar_tex[i] = t as Texture2D
\t\t\t\t\tbreak
\t\t\t# Image.load fallback for jpg not imported as Texture
\t\t\tvar img := Image.new()
\t\t\tvar abs_path := p.replace("res://", "")
\t\t\t# try project path at runtime is limited; ResourceLoader is primary
\tchar_loaded = true
\tprint("[chars] loaded: ", char_tex[0] != null, char_tex[1] != null, char_tex[2] != null, char_tex[3] != null)'''

if old_load in src:
    src = src.replace(old_load, new_load)
    print("+ replaced _load_char_textures")
else:
    # inject if signature exists but body differs
    if "func _load_char_textures" in src:
        src = re.sub(
            r"func _load_char_textures\(\) -> void:[\s\S]*?(?=\nfunc )",
            new_load + "\n\n",
            src,
            count=1,
        )
        print("+ regex replaced _load_char_textures")
    else:
        print("! could not find _load_char_textures")

# Add UI texture vars if missing
if "var ui_menu: Texture2D" not in src:
    src = src.replace(
        "var char_loaded: bool = false",
        "var char_loaded: bool = false\nvar ui_menu: Texture2D\nvar ui_char_select: Texture2D\nvar ui_loaded: bool = false",
    )
    print("+ ui texture vars")

if "func _load_ui_textures" not in src:
    ui_fn = '''
func _load_ui_textures() -> void:
\tif ui_loaded:
\t\treturn
\tvar menu_paths := ["res://assets/ui/menu.jpg", "res://assets/ui/menu.png", "res://assets/ui/intro.jpg"]
\tvar char_paths := ["res://assets/ui/char_select.jpg", "res://assets/ui/char_select.png"]
\tfor p in menu_paths:
\t\tif ResourceLoader.exists(p):
\t\t\tui_menu = load(p) as Texture2D
\t\t\tbreak
\tfor p in char_paths:
\t\tif ResourceLoader.exists(p):
\t\t\tui_char_select = load(p) as Texture2D
\t\t\tbreak
\tui_loaded = true
'''
    src = src.replace("func _ready() -> void:", ui_fn + "\nfunc _ready() -> void:")
    if "_load_ui_textures()" not in src:
        src = src.replace(
            "_load_char_textures()",
            "_load_char_textures()\n\t_load_ui_textures()",
            1,
        )
    print("+ ui load function")

# Menu: draw background image if available
if "if ui_menu != null:" not in src:
    src = src.replace(
        "func _draw_menu() -> void:\n\tvar vs := get_viewport_rect().size\n\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.03, 0.05, 0.09))",
        "func _draw_menu() -> void:\n\tvar vs := get_viewport_rect().size\n\tif ui_menu != null:\n\t\tdraw_texture_rect(ui_menu, Rect2(Vector2.ZERO, vs), false)\n\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0, 0, 0, 0.45))\n\telse:\n\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.03, 0.05, 0.09))",
    )
    print("+ menu bg texture")

# Char select: use real textures larger
if "# REAL_CHAR_SELECT" not in src:
    # Make fighter scale bigger on char select
    src = src.replace(
        "_draw_fighter(x + cell_w * 0.5 - 7, vs.y * 0.52, GameState.CHAR_COLORS[i], true, 1.8, false, i)",
        "# REAL_CHAR_SELECT\n\t\t_draw_fighter(x + cell_w * 0.5 - 7, vs.y * 0.55, GameState.CHAR_COLORS[i], true, 2.4, false, i)",
    )
    print("+ bigger char select fighters")

# Title Persian
src = src.replace('draw_string(ThemeDB.fallback_font, Vector2(64, 100), "Regional Power"',
                  'draw_string(ThemeDB.fallback_font, Vector2(64, 100), "شورش به کشور"')

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("patch_real_chars.py done")
