#!/bin/bash
set -e
# Restore main.gd from last good dual-BGM commit, then add (1) filenames
GOOD_URL="https://raw.githubusercontent.com/mrfokolaii-jpg/regional-power/c1dd8545a6d7679ec2ab9b81ff316a7a55159164/godot/scripts/main.gd"
mkdir -p godot/scripts
curl -fsSL -o godot/scripts/main.gd "$GOOD_URL"
# Inject paths for uploaded filenames with space and (1)
python3 - <<'PY'
from pathlib import Path
p = Path("godot/scripts/main.gd")
s = p.read_text(encoding="utf-8")
old = '''\tif kind == "menu":
\t\tpaths = ["res://assets/audio/bgm_menu.ogg", "res://assets/audio/bgm_menu.mp3", "res://assets/audio/8bit_war_theme.ogg", "res://assets/audio/8bit_war_theme.mp3"]
\telse:
\t\tpaths = ["res://assets/audio/bgm_action.ogg", "res://assets/audio/bgm_action.mp3", "res://assets/audio/war_game_theme_intense.ogg", "res://assets/audio/war_game_theme_intense.mp3", "res://assets/audio/bgm.ogg"]'''
new = '''\tif kind == "menu":
\t\tpaths = [
\t\t\t"res://assets/audio/bgm_menu.ogg", "res://assets/audio/bgm_menu.mp3",
\t\t\t"res://assets/audio/8bit_war_theme.ogg", "res://assets/audio/8bit_war_theme.mp3",
\t\t\t"res://assets/audio/8bit_war_theme (1).mp3",
\t\t]
\telse:
\t\tpaths = [
\t\t\t"res://assets/audio/bgm_action.ogg", "res://assets/audio/bgm_action.mp3",
\t\t\t"res://assets/audio/war_game_theme_intense.ogg", "res://assets/audio/war_game_theme_intense.mp3",
\t\t\t"res://assets/audio/war_game_theme_intense (1).mp3",
\t\t\t"res://assets/audio/bgm.ogg",
\t\t]'''
if old in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("paths patched")
else:
    print("paths pattern not found - left as-is")
print("main.gd lines", len(p.read_text().splitlines()))
assert "Mode.INTRO" in p.read_text()
print("restore_main_bgm OK")
PY
