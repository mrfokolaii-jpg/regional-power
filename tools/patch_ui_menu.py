#!/usr/bin/env python3
"""Add INTRO mode + full-bleed char select / intro art."""
from pathlib import Path

p = Path('godot/scripts/main.gd')
t = p.read_text(encoding='utf-8')

# Expand Mode enum
if 'INTRO' not in t:
    t = t.replace(
        'enum Mode { MENU, CHAR, PLAY, RESULT }',
        'enum Mode { INTRO, MENU, CHAR, PLAY, RESULT }',
        1
    )
    print('enum INTRO added')

# Start on intro
if 'mode: Mode = Mode.MENU' in t:
    t = t.replace('mode: Mode = Mode.MENU', 'mode: Mode = Mode.INTRO', 1)
    print('start INTRO')

# UI texture vars
if 'ui_intro' not in t:
    marker = 'var char_loaded: bool = false'
    if marker in t:
        t = t.replace(marker, marker + '''
var ui_intro: Texture2D = null
var ui_char_select: Texture2D = null
var intro_t: float = 0.0
''', 1)
        print('ui vars')

# Load UI textures in _load_char_textures or after
load_ui = '''
func _load_ui_textures() -> void:
	for path_tex in [["res://assets/ui/intro.jpg", "intro"], ["res://assets/ui/char_select.jpg", "char"]]:
		var path: String = path_tex[0]
		var tex: Texture2D = null
		if ResourceLoader.exists(path):
			tex = load(path) as Texture2D
		if tex == null and FileAccess.file_exists(path):
			var img := Image.new()
			if img.load(path) == OK:
				tex = ImageTexture.create_from_image(img)
		if path_tex[1] == "intro":
			ui_intro = tex
		else:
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
        print('ui load hooked')

# Intro timer in process
if 'intro_t' in t and 'Mode.INTRO' in t:
    if 'mode == Mode.INTRO' not in t:
        old = 'if mode == Mode.PLAY:'
        # insert before PLAY handling in _process
        needle = '\tif mode == Mode.PLAY:\n\t\t_update_play(dt)'
        insert = '''\tif mode == Mode.INTRO:\n\t\tintro_t += dt\n\t\tif intro_t > 3.5:\n\t\t\tmode = Mode.MENU\n\t''' + needle
        if needle in t:
            t = t.replace(needle, insert, 1)
            print('intro process')

# Draw match
if 'Mode.INTRO:' not in t.split('_draw()')[1] if '_draw()' in t else '':
    t = t.replace(
        'match mode:\n\t\tMode.MENU: _draw_menu()',
        'match mode:\n\t\tMode.INTRO: _draw_intro()\n\t\tMode.MENU: _draw_menu()',
        1
    )
    print('draw match intro')

# Intro + char draw functions
draw_funcs = '''
func _draw_intro() -> void:
	var vs := get_viewport_rect().size
	draw_rect(Rect2(Vector2.ZERO, vs), Color(0.02, 0.02, 0.05))
	if ui_intro != null:
		var tw := float(ui_intro.get_width())
		var th := float(ui_intro.get_height())
		var scale := maxf(vs.x / tw, vs.y / th)
		var dw := tw * scale
		var dh := th * scale
		draw_texture_rect(ui_intro, Rect2((vs.x - dw) * 0.5, (vs.y - dh) * 0.5, dw, dh), false)
	else:
		draw_string(ThemeDB.fallback_font, Vector2(vs.x * 0.5 - 120, vs.y * 0.4), "شورش به کشور", HORIZONTAL_ALIGNMENT_LEFT, -1, 40, Color(0.86, 0.72, 0.31))
	# fade overlay + title
	var a := clampf(1.0 - intro_t / 3.2, 0.0, 0.55)
	draw_rect(Rect2(0, vs.y - 100, vs.x, 100), Color(0, 0, 0, 0.55 + a * 0.3))
	draw_string(ThemeDB.fallback_font, Vector2(vs.x * 0.5 - 90, vs.y - 55), "ضربه بزنید برای شروع", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(0.9, 0.9, 0.92))

'''

if 'func _draw_intro()' not in t:
    idx = t.find('func _draw_menu()')
    if idx > 0:
        t = t[:idx] + draw_funcs + t[idx:]
        print('draw_intro added')

# Replace _draw_char with image-based version
old_char = None
if 'func _draw_char()' in t:
    start = t.find('func _draw_char()')
    end = t.find('\nfunc ', start + 5)
    if start > 0 and end > start:
        new_char = '''func _draw_char() -> void:
	var vs := get_viewport_rect().size
	draw_rect(Rect2(Vector2.ZERO, vs), Color(0.04, 0.06, 0.12))
	if ui_char_select != null:
		# full art background
		var tw := float(ui_char_select.get_width())
		var th := float(ui_char_select.get_height())
		var scale := maxf(vs.x / tw, vs.y / th)
		var dw := tw * scale
		var dh := th * scale
		draw_texture_rect(ui_char_select, Rect2((vs.x - dw) * 0.5, (vs.y - dh) * 0.5, dw, dh), false)
		draw_rect(Rect2(0, 0, vs.x, vs.y), Color(0, 0, 0, 0.25))
	else:
		draw_string(ThemeDB.fallback_font, Vector2(vs.x * 0.5 - 80, 55), "انتخاب مبارز", HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Color(0.86, 0.72, 0.31))
		var cell_w := (vs.x - 60.0) / 4.0
		for i in range(4):
			var x := 30.0 + i * cell_w
			var sel := i == GameState.selected_char
			draw_rect(Rect2(x, 90, cell_w - 14, vs.y - 210), Color(0.16, 0.22, 0.14) if sel else Color(0.07, 0.09, 0.14))
			if sel:
				draw_rect(Rect2(x, 90, cell_w - 14, vs.y - 210), GameState.CHAR_COLORS[i], false, 3.0)
			_draw_fighter(x + cell_w * 0.5 - 7, vs.y * 0.52, GameState.CHAR_COLORS[i], true, 1.8, false, i)
			draw_string(ThemeDB.fallback_font, Vector2(x + cell_w * 0.5 - 30, vs.y - 160), GameState.CHAR_NAMES[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color.WHITE)
	# selection highlight over 4 columns of the art
	var cell_w2 := vs.x / 4.0
	var sel_i := GameState.selected_char
	draw_rect(Rect2(sel_i * cell_w2 + 4, 20, cell_w2 - 8, vs.y - 100), Color(0.2, 0.9, 0.4, 0.18), false, 4.0)
	draw_string(ThemeDB.fallback_font, Vector2(vs.x * 0.5 - 70, 36), "انتخاب مبارز", HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color(0.86, 0.72, 0.31))
	_btn(Rect2(vs.x * 0.5 - 90, vs.y - 56, 180, 42), "تأیید")

'''
        t = t[:start] + new_char + t[end:]
        print('draw_char replaced')

# Touch on intro -> menu
if 'Mode.INTRO' in t and 'mode = Mode.MENU' in t:
    # in _on_down match, add INTRO case
    if 'Mode.INTRO:' not in t[t.find('func _on_down'):t.find('func _on_up') if 'func _on_up' in t else len(t)]:
        t = t.replace(
            'match mode:\n\t\tMode.MENU:',
            'match mode:\n\t\tMode.INTRO:\n\t\t\tmode = Mode.MENU\n\t\tMode.MENU:',
            1
        )
        print('intro touch')

p.write_text(t, encoding='utf-8')
print('patch_ui_menu done')
