#!/usr/bin/env python3
from pathlib import Path
p = Path("godot/scripts/main.gd")
s = p.read_text(encoding="utf-8")
old = '''	if kind == "menu":
		paths = ["res://assets/audio/bgm_menu.ogg", "res://assets/audio/bgm_menu.mp3", "res://assets/audio/8bit_war_theme.ogg", "res://assets/audio/8bit_war_theme.mp3"]
	else:
		paths = ["res://assets/audio/bgm_action.ogg", "res://assets/audio/bgm_action.mp3", "res://assets/audio/war_game_theme_intense.ogg", "res://assets/audio/war_game_theme_intense.mp3", "res://assets/audio/bgm.ogg"]'''
new = '''	if kind == "menu":
		paths = [
			"res://assets/audio/bgm_menu.ogg", "res://assets/audio/bgm_menu.mp3",
			"res://assets/audio/8bit_war_theme.ogg", "res://assets/audio/8bit_war_theme.mp3",
			"res://assets/audio/8bit_war_theme (1).mp3",
		]
	else:
		paths = [
			"res://assets/audio/bgm_action.ogg", "res://assets/audio/bgm_action.mp3",
			"res://assets/audio/war_game_theme_intense.ogg", "res://assets/audio/war_game_theme_intense.mp3",
			"res://assets/audio/war_game_theme_intense (1).mp3",
			"res://assets/audio/bgm.ogg",
		]'''
if old in s:
	s = s.replace(old, new, 1)
	p.write_text(s, encoding="utf-8")
	print("OK")
else:
	print("pattern miss")
	raise SystemExit(1)
