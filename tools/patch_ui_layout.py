#!/usr/bin/env python3
"""Improve button cluster positions to match classic mobile beat-em-up."""
from pathlib import Path
p = Path('godot/scripts/main.gd')
t = p.read_text(encoding='utf-8')
old = '''func _layout_buttons() -> void:
	var vs := get_viewport_rect().size
	var rx := vs.x - 120.0
	var ry := vs.y - 130.0
	btn_punch = Rect2(rx - 40, ry - 40, 80, 80)
	btn_kick = Rect2(rx - 130, ry - 20, 70, 70)
	btn_jump = Rect2(rx - 50, ry - 130, 66, 66)
	btn_slide = Rect2(rx - 140, ry - 100, 62, 62)
	btn_special = Rect2(rx + 10, ry - 140, 60, 60)
	btn_shield = Rect2(rx - 90, ry - 170, 56, 56)
	stick_center = Vector2(120, vs.y - 120)
	if stick_id < 0:
		stick_knob = stick_center
'''
new = '''func _layout_buttons() -> void:
	var vs := get_viewport_rect().size
	# Left: big virtual stick | Right: action cluster (like classic mobile brawlers)
	var rx := vs.x - 100.0
	var ry := vs.y - 110.0
	btn_punch = Rect2(rx - 30, ry - 30, 88, 88)
	btn_kick = Rect2(rx - 130, ry - 10, 78, 78)
	btn_jump = Rect2(rx - 40, ry - 125, 72, 72)
	btn_slide = Rect2(rx - 135, ry - 95, 68, 68)
	btn_special = Rect2(rx + 15, ry - 130, 64, 64)
	btn_shield = Rect2(rx - 85, ry - 165, 60, 60)
	stick_center = Vector2(110, vs.y - 110)
	stick_r = 95.0
	if stick_id < 0:
		stick_knob = stick_center
'''
if old in t:
    t = t.replace(old, new, 1)
    print('layout patched')
else:
    print('layout block not found — skip')
# Prefer loading textures via Image if ResourceLoader fails
old_load = '''func _load_char_textures() -> void:
	if char_loaded:
		return
	char_tex = [null, null, null, null]
	var paths := [
		"res://assets/characters/iran.png",
		"res://assets/characters/russia.png",
		"res://assets/characters/china.png",
		"res://assets/characters/korea.png",
	]
	for i in range(4):
		if ResourceLoader.exists(paths[i]):
			char_tex[i] = load(paths[i]) as Texture2D
	char_loaded = true
'''
new_load = '''func _load_char_textures() -> void:
	if char_loaded:
		return
	char_tex = [null, null, null, null]
	var paths := [
		"res://assets/characters/iran.png",
		"res://assets/characters/russia.png",
		"res://assets/characters/china.png",
		"res://assets/characters/korea.png",
	]
	for i in range(4):
		var tex: Texture2D = null
		if ResourceLoader.exists(paths[i]):
			tex = load(paths[i]) as Texture2D
		if tex == null and FileAccess.file_exists(paths[i]):
			var img := Image.new()
			if img.load(paths[i]) == OK:
				tex = ImageTexture.create_from_image(img)
		char_tex[i] = tex
	char_loaded = true
'''
if old_load in t:
    t = t.replace(old_load, new_load, 1)
    print('texture load patched')
p.write_text(t, encoding='utf-8')
print('ui patch done')
