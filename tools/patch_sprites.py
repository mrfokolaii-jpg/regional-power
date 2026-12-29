#!/usr/bin/env python3
"""Wire horizontal sprite sheets (walk/punch/kick/special) into main.gd."""
from pathlib import Path

p = Path('godot/scripts/main.gd')
t = p.read_text(encoding='utf-8')

# Insert sprite state vars after char_loaded
marker = 'var char_loaded: bool = false'
insert_vars = '''var char_loaded: bool = false
var sprite_sheets: Dictionary = {}  # country_idx -> {walk,punch,kick,special: Texture2D}
var anim_name: String = "idle"
var anim_frame: float = 0.0
var anim_playing: bool = false
var anim_once: bool = false
'''
if 'sprite_sheets' not in t and marker in t:
    t = t.replace(marker, insert_vars, 1)
    print('vars inserted')

# Replace texture loader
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
	var countries := ["iran", "russia", "china", "korea"]
	var actions := ["walk", "punch", "kick", "special"]
	for i in range(4):
		var sheets: Dictionary = {}
		for act in actions:
			var path := "res://assets/sprites/%s/%s.jpg" % [countries[i], act]
			var tex: Texture2D = null
			if ResourceLoader.exists(path):
				tex = load(path) as Texture2D
			if tex == null and FileAccess.file_exists(path):
				var img := Image.new()
				if img.load(path) == OK:
					tex = ImageTexture.create_from_image(img)
			if tex != null:
				sheets[act] = tex
				# first available frame sheet also used as static portrait
				if char_tex[i] == null:
					char_tex[i] = tex
		sprite_sheets[i] = sheets
		# fallback static portraits
		if char_tex[i] == null:
			var fb := "res://assets/characters/%s.png" % countries[i]
			if ResourceLoader.exists(fb):
				char_tex[i] = load(fb) as Texture2D
	char_loaded = true
'''

if old_load in t:
    t = t.replace(old_load, new_load, 1)
    print('loader replaced')
elif 'sprite_sheets' not in t or 'assets/sprites' not in t:
    # try softer match
    if 'func _load_char_textures()' in t and 'assets/sprites' not in t:
        start = t.find('func _load_char_textures()')
        end = t.find('\nfunc ', start + 5)
        if start >= 0 and end > start:
            t = t[:start] + new_load + t[end:]
            print('loader replaced by block')

# Animation helper functions before _draw_fighter
anim_funcs = '''
func _frame_count(act: String) -> int:
	if act == "walk":
		return 8
	return 6

func _play_anim(name: String, once: bool = false) -> void:
	if anim_name == name and anim_playing and once:
		return
	if anim_name != name:
		anim_frame = 0.0
	anim_name = name
	anim_playing = true
	anim_once = once

func _update_anim(dt: float) -> void:
	if not anim_playing:
		return
	var speed := 10.0 if anim_name == "walk" else 12.0
	anim_frame += dt * speed
	var n := _frame_count(anim_name)
	if anim_once and anim_frame >= float(n):
		anim_playing = false
		anim_name = "idle"
		anim_frame = 0.0
	elif not anim_once:
		if anim_frame >= float(n):
			anim_frame = fmod(anim_frame, float(n))

func _draw_sheet_frame(tex: Texture2D, x: float, y: float, face_right: bool, sc: float, frame: int, frames: int) -> void:
	if tex == null or frames < 1:
		return
	var fw: float = float(tex.get_width()) / float(frames)
	var fh: float = float(tex.get_height())
	var th: float = 150.0 * sc
	var tw: float = th * (fw / maxf(1.0, fh))
	var src := Rect2(fw * float(frame), 0, fw, fh)
	var dest := Rect2(x - tw * 0.5, y - th, tw, th)
	draw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.25))
	if face_right:
		draw_texture_rect_region(tex, dest, src)
	else:
		draw_set_transform(Vector2(x, 0), 0, Vector2(-1, 1))
		draw_texture_rect_region(tex, Rect2(-tw * 0.5, y - th, tw, th), src)
		draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)

'''

if '_draw_sheet_frame' not in t:
    idx = t.find('func _draw_fighter(')
    if idx > 0:
        t = t[:idx] + anim_funcs + t[idx:]
        print('anim funcs inserted')

# Hook anim update into play loop
if '_update_anim(dt)' not in t:
    t = t.replace(
        'if mode == Mode.PLAY:\n\t\t_update_play(dt)',
        'if mode == Mode.PLAY:\n\t\t_update_play(dt)\n\t\t_update_anim(dt)',
        1
    )
    print('anim update hooked')

# Drive walk/idle from movement
if 'move_x' in t and '_play_anim("walk"' not in t:
    old_move = 'px = clampf(px + move_x * spd * dt, 60.0, 2200.0)'
    new_move = '''px = clampf(px + move_x * spd * dt, 60.0, 2200.0)
	if not anim_once:
		if absf(move_x) > 0.12 and on_ground:
			_play_anim("walk", false)
		else:
			if anim_name == "walk":
				anim_name = "idle"
				anim_playing = false
				anim_frame = 0.0'''
    if old_move in t:
        t = t.replace(old_move, new_move, 1)
        print('walk drive added')

# Trigger anims on actions — find punch/kick/special in _press if present
if '_press' in t and '_play_anim("punch"' not in t:
    # soft insert after common punch trigger patterns
    for pat, anim in [
        ('punch_cd = ', 'punch'),
        ('kick_cd = ', 'kick'),
        ('special_cd = ', 'special'),
        ('jump_v = ', 'special'),
    ]:
        # only first occurrence of cooldown set when pressing
        pass

# Improve _draw_fighter to use sheet frames for player
old_draw_start = '''func _draw_fighter(x: float, y: float, col: Color, face_right: bool, sc: float, armed: bool, style: int) -> void:
	var s := sc
	var dir := 1.0 if face_right else -1.0
	# High-quality sprite for playable characters
	if style >= 0 and style < char_tex.size() and char_tex[style] != null:
		var tex: Texture2D = char_tex[style]
		var th: float = 150.0 * s
		var tw: float = th * float(tex.get_width()) / float(maxi(1, tex.get_height()))
		var dest := Rect2(x - tw * 0.5, y - th, tw, th)
		draw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.25))
		if face_right:
			draw_texture_rect(tex, dest, false)
		else:
			draw_set_transform(Vector2(x, 0), 0, Vector2(-1, 1))
			draw_texture_rect(tex, Rect2(-tw * 0.5, y - th, tw, th), false)
			draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
		return
'''

new_draw_start = '''func _draw_fighter(x: float, y: float, col: Color, face_right: bool, sc: float, armed: bool, style: int) -> void:
	var s := sc
	var dir := 1.0 if face_right else -1.0
	# Animated sprite sheets for playable characters
	if style >= 0 and sprite_sheets.has(style):
		var sheets: Dictionary = sprite_sheets[style]
		var act := anim_name if style == GameState.selected_char else "walk"
		if act == "idle":
			act = "walk"
		if sheets.has(act):
			var tex: Texture2D = sheets[act]
			var frames := _frame_count(act)
			var fr := int(anim_frame) % frames if style == GameState.selected_char else 0
			if act == "idle" or (not anim_playing and style == GameState.selected_char):
				fr = 0
				act = "walk"
				if sheets.has("walk"):
					tex = sheets["walk"]
					frames = _frame_count("walk")
			_draw_sheet_frame(tex, x, y, face_right, s, fr, frames)
			return
		elif char_tex.size() > style and char_tex[style] != null:
			var tex2: Texture2D = char_tex[style]
			var th2: float = 150.0 * s
			var tw2: float = th2 * float(tex2.get_width()) / float(maxi(1, tex2.get_height()))
			var dest2 := Rect2(x - tw2 * 0.5, y - th2, tw2, th2)
			draw_circle(Vector2(x, y + 4), tw2 * 0.28, Color(0, 0, 0, 0.25))
			if face_right:
				draw_texture_rect(tex2, dest2, false)
			else:
				draw_set_transform(Vector2(x, 0), 0, Vector2(-1, 1))
				draw_texture_rect(tex2, Rect2(-tw2 * 0.5, y - th2, tw2, th2), false)
				draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
			return
	elif style >= 0 and style < char_tex.size() and char_tex[style] != null:
		var tex: Texture2D = char_tex[style]
		var th: float = 150.0 * s
		var tw: float = th * float(tex.get_width()) / float(maxi(1, tex.get_height()))
		var dest := Rect2(x - tw * 0.5, y - th, tw, th)
		draw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.25))
		if face_right:
			draw_texture_rect(tex, dest, false)
		else:
			draw_set_transform(Vector2(x, 0), 0, Vector2(-1, 1))
			draw_texture_rect(tex, Rect2(-tw * 0.5, y - th, tw, th), false)
			draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
		return
'''

if old_draw_start in t:
    t = t.replace(old_draw_start, new_draw_start, 1)
    print('draw_fighter patched')

# Inject play anim on attack in _press body via simple string search for common patterns
if 'func _press' in t:
    # Add after punch_cd assignment patterns
    import re
    def add_anim(src, cooldown_key, anim):
        # after lines like punch_cd = 0.35
        pattern = rf'({cooldown_key}\s*=\s*[0-9.]+)'
        def repl(m):
            return m.group(1) + f'\n\t\t\t_play_anim("{anim}", true)'
        return re.sub(pattern, repl, src, count=1)
    t2 = add_anim(t, 'punch_cd', 'punch')
    t2 = add_anim(t2, 'kick_cd', 'kick')
    t2 = add_anim(t2, 'special_cd', 'special')
    if t2 != t:
        t = t2
        print('attack anims hooked')

p.write_text(t, encoding='utf-8')
print('patch_sprites done, size', len(t))
