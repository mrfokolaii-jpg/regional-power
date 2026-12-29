#!/usr/bin/env python3
"""Intro art as main menu + professional char select. Flow: MENU -> CHAR -> PLAY."""
from pathlib import Path

p = Path('godot/scripts/main.gd')
t = p.read_text(encoding='utf-8')

# Mode enum — keep MENU first (no forced INTRO auto)
if 'enum Mode { MENU, CHAR, PLAY, RESULT }' in t and 'INTRO' not in t:
    pass  # ok
elif 'enum Mode { INTRO, MENU, CHAR, PLAY, RESULT }' in t:
    t = t.replace(
        'enum Mode { INTRO, MENU, CHAR, PLAY, RESULT }',
        'enum Mode { MENU, CHAR, PLAY, RESULT }',
        1
    )
    print('enum cleaned')

if 'mode: Mode = Mode.INTRO' in t:
    t = t.replace('mode: Mode = Mode.INTRO', 'mode: Mode = Mode.MENU', 1)

# UI textures
if 'ui_menu' not in t:
    marker = 'var char_loaded: bool = false'
    if marker in t:
        t = t.replace(marker, marker + '''
var ui_menu: Texture2D = null
var ui_char_select: Texture2D = null
var menu_spark: float = 0.0
''', 1)
        print('ui vars')

# Remove old intro vars if present
t = t.replace('var ui_intro: Texture2D = null\n', '')
t = t.replace('var intro_t: float = 0.0\n', '')

load_ui = '''
func _load_ui_textures() -> void:
	for path_tex in [["res://assets/ui/menu.jpg", "menu"], ["res://assets/ui/char_select.jpg", "char"], ["res://assets/ui/intro.jpg", "menu"]]:
		var path: String = path_tex[0]
		var tex: Texture2D = null
		if ResourceLoader.exists(path):
			tex = load(path) as Texture2D
		if tex == null and FileAccess.file_exists(path):
			var img := Image.new()
			if img.load(path) == OK:
				tex = ImageTexture.create_from_image(img)
		if path_tex[1] == "menu" and tex != null:
			ui_menu = tex
		elif path_tex[1] == "char":
			ui_char_select = tex
'''

if '_load_ui_textures' not in t:
    idx = t.find('func _ready()')
    if idx > 0:
        t = t[:idx] + load_ui + '\n' + t[idx:]
        t = t.replace(
            '_load_char_textures()\n\tstages = StageDB.all()',
            '_load_char_textures()\n\t_load_ui_textures()\n\tstages = StageDB.all()',
            1
        )
        print('ui load')
else:
    # replace old load function body if present
    if 'ui_intro' in t:
        start = t.find('func _load_ui_textures()')
        end = t.find('\nfunc ', start + 5)
        if start > 0 and end > start:
            t = t[:start] + load_ui + t[end:]
            print('ui load replaced')

# Sparkle timer
if 'menu_spark' in t and 'menu_spark +=' not in t:
    needle = '\tif mode == Mode.PLAY:\n\t\t_update_play(dt)'
    if needle in t:
        t = t.replace(needle, '\tif mode == Mode.MENU or mode == Mode.CHAR:\n\t\tmenu_spark += dt\n\tif mode == Mode.PLAY:\n\t\t_update_play(dt)', 1)
        print('spark process')

# Remove INTRO from match draw
t = t.replace('Mode.INTRO: _draw_intro()\n\t\t', '')

# Replace _draw_menu with art version
if 'func _draw_menu()' in t:
    start = t.find('func _draw_menu()')
    end = t.find('\nfunc ', start + 5)
    if start > 0 and end > start:
        new_menu = '''func _draw_menu() -> void:
	var vs := get_viewport_rect().size
	draw_rect(Rect2(Vector2.ZERO, vs), Color(0.02, 0.03, 0.06))
	if ui_menu != null:
		var tw := float(ui_menu.get_width())
		var th := float(ui_menu.get_height())
		var scale := maxf(vs.x / tw, vs.y / th)
		var dw := tw * scale
		var dh := th * scale
		draw_texture_rect(ui_menu, Rect2((vs.x - dw) * 0.5, (vs.y - dh) * 0.5, dw, dh), false)
	else:
		# fallback 4-panel look
		for i in range(4):
			var x := i * vs.x / 4.0
			draw_rect(Rect2(x, 0, vs.x / 4.0 - 2, vs.y), Color(0.05 + i * 0.02, 0.06, 0.1))
			_draw_fighter(x + vs.x / 8.0, vs.y * 0.55, GameState.CHAR_COLORS[i], true, 2.2, false, i)
		draw_string(ThemeDB.fallback_font, Vector2(40, vs.y * 0.42), "شورش به کشور", HORIZONTAL_ALIGNMENT_LEFT, -1, 42, Color(0.9, 0.78, 0.25))
		draw_string(ThemeDB.fallback_font, Vector2(40, vs.y * 0.48), "داستان پاکسازی ۱۰۰ شهر", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(0.75, 0.75, 0.8))
	# bottom buttons: قبلی | شخصیت | شروع | بعدی
	var bw := 110.0
	var bh := 40.0
	var by := vs.y - 58.0
	var gap := (vs.x - bw * 4.0) / 5.0
	_btn(Rect2(gap, by, bw, bh), "قبلی")
	_btn(Rect2(gap * 2 + bw, by, bw, bh), "شخصیت")
	_btn(Rect2(gap * 3 + bw * 2, by, bw, bh), "شروع")
	_btn(Rect2(gap * 4 + bw * 3, by, bw, bh), "بعدی")

'''
        t = t[:start] + new_menu + t[end:]
        print('draw_menu replaced')

# Char select
if 'func _draw_char()' in t:
    start = t.find('func _draw_char()')
    end = t.find('\nfunc ', start + 5)
    if start > 0 and end > start:
        new_char = '''func _draw_char() -> void:
	var vs := get_viewport_rect().size
	draw_rect(Rect2(Vector2.ZERO, vs), Color(0.04, 0.06, 0.12))
	if ui_char_select != null:
		var tw := float(ui_char_select.get_width())
		var th := float(ui_char_select.get_height())
		var scale := maxf(vs.x / tw, vs.y / th)
		var dw := tw * scale
		var dh := th * scale
		draw_texture_rect(ui_char_select, Rect2((vs.x - dw) * 0.5, (vs.y - dh) * 0.5, dw, dh), false)
		draw_rect(Rect2(0, 0, vs.x, vs.y), Color(0, 0, 0, 0.2))
	else:
		draw_string(ThemeDB.fallback_font, Vector2(vs.x * 0.5 - 80, 48), "انتخاب مبارز", HORIZONTAL_ALIGNMENT_LEFT, -1, 32, Color(0.86, 0.72, 0.31))
		var cell_w := (vs.x - 40.0) / 4.0
		for i in range(4):
			var x := 20.0 + i * cell_w
			var sel := i == GameState.selected_char
			draw_rect(Rect2(x, 80, cell_w - 12, vs.y - 180), Color(0.12, 0.18, 0.12) if sel else Color(0.07, 0.09, 0.14))
			if sel:
				draw_rect(Rect2(x, 80, cell_w - 12, vs.y - 180), GameState.CHAR_COLORS[i], false, 3.0)
			_draw_fighter(x + cell_w * 0.5 - 6, vs.y * 0.5, GameState.CHAR_COLORS[i], true, 1.7, false, i)
			draw_string(ThemeDB.fallback_font, Vector2(x + 20, vs.y - 130), GameState.CHAR_NAMES[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color.WHITE)
	# selection frame on 4 columns
	var cell := vs.x / 4.0
	var si := GameState.selected_char
	draw_rect(Rect2(si * cell + 6, 16, cell - 12, vs.y - 90), Color(0.25, 0.95, 0.45, 0.22), false, 4.0)
	draw_string(ThemeDB.fallback_font, Vector2(vs.x * 0.5 - 70, 32), "انتخاب مبارز", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(0.9, 0.78, 0.25))
	_btn(Rect2(vs.x * 0.5 - 90, vs.y - 56, 180, 42), "تأیید")

'''
        t = t[:start] + new_char + t[end:]
        print('draw_char replaced')

# Remove _draw_intro if present
if 'func _draw_intro()' in t:
    start = t.find('func _draw_intro()')
    end = t.find('\nfunc ', start + 5)
    if start > 0 and end > start:
        t = t[:start] + t[end:]
        print('removed draw_intro')

# Touch handling for menu buttons — patch _on_down MENU case if simple
# Ensure شخصیت goes to CHAR, شروع requires char then PLAY
if 'Mode.MENU:' in t and 'شخصیت' not in t[t.find('Mode.MENU:'):t.find('Mode.MENU:')+800]:
    # soft: leave existing menu touch; patch_ui_layout may handle
    pass

# Char confirm -> PLAY
if 'Mode.CHAR:' in t:
    pass

p.write_text(t, encoding='utf-8')
print('patch_ui_menu done')
