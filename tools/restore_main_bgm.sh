#!/bin/bash
set -e
GOOD_URL="https://raw.githubusercontent.com/mrfokolaii-jpg/regional-power/c1dd8545a6d7679ec2ab9b81ff316a7a55159164/godot/scripts/main.gd"
mkdir -p godot/scripts
# No curl in godot-ci container — use Python
python3 - <<'FETCH'
import urllib.request
from pathlib import Path
url = "https://raw.githubusercontent.com/mrfokolaii-jpg/regional-power/c1dd8545a6d7679ec2ab9b81ff316a7a55159164/godot/scripts/main.gd"
path = Path("godot/scripts/main.gd")
print("Downloading main.gd...")
with urllib.request.urlopen(url, timeout=60) as r:
    data = r.read()
path.write_bytes(data)
print("Downloaded", len(data), "bytes")
assert b"Mode.INTRO" in data
FETCH
python3 - <<'PY'
from pathlib import Path
import re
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
    print("+ BGM paths")

s = s.replace(
    "_stop_intro_video(); mode = Mode.CHAR; _play_bgm(\"menu\")",
    "_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")",
)
s = s.replace(
    "_stop_intro_video(); mode = Mode.CHAR",
    "_stop_intro_video(); mode = Mode.MENU",
)
s = re.sub(
    r"(elif intro_t > 18\.0:\n\t\t\t_stop_intro_video\(\); mode = Mode\.)CHAR",
    r"\1MENU",
    s,
)
s = re.sub(
    r"(if intro_vp and intro_vp\.stream and not intro_vp\.is_playing\(\) and intro_t > 1\.0:\n\t\t\t_stop_intro_video\(\); mode = Mode\.)CHAR",
    r"\1MENU",
    s,
)
s = s.replace(
    "if intro_vp: intro_vp.visible = false\n\tmode = Mode.CHAR",
    "if intro_vp: intro_vp.visible = false\n\tmode = Mode.MENU",
)
print("+ intro -> MENU")

old_start = '''\t\t\t\telif pos.x > vs.x * 0.40 and pos.x < vs.x * 0.65:
\t\t\t\t\tif not char_confirmed:
\t\t\t\t\t\tmode = Mode.CHAR; _play_bgm("menu")
\t\t\t\t\telif preview <= GameState.unlocked_stage:
\t\t\t\t\t\t_start_stage(preview)
\t\t\t\t\telse:
\t\t\t\t\t\t_toast("قفل")'''
new_start = '''\t\t\t\telif pos.x > vs.x * 0.40 and pos.x < vs.x * 0.65:
\t\t\t\t\tmode = Mode.CHAR
\t\t\t\t\t_play_bgm("menu")'''
if old_start in s:
    s = s.replace(old_start, new_start, 1)
    print("+ Start -> CHAR")
else:
    s2, n = re.subn(
        r"(Mode\.MENU:.*?pos\.x > vs\.x \* 0\.40 and pos\.x < vs\.x \* 0\.65:\n)(.*?)(\n\t\t\t\telif pos\.x > vs\.x \* 0\.65)",
        r"\1\t\t\t\t\tmode = Mode.CHAR\n\t\t\t\t\t_play_bgm(\"menu\")\3",
        s,
        count=1,
        flags=re.S,
    )
    if n:
        s = s2
        print("+ Start soft -> CHAR")
    else:
        print("! Start pattern miss")

old_confirm = 'GameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU; _play_bgm("menu")'
if old_confirm in s:
    s = s.replace(old_confirm, 'GameState.save(); char_confirmed = true; _stop_intro_video(); _start_stage(preview)', 1)
    print("+ Confirm -> PLAY")
else:
    old_confirm2 = 'GameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU'
    if old_confirm2 in s:
        s = s.replace(old_confirm2, 'GameState.save(); char_confirmed = true; _stop_intro_video(); _start_stage(preview)', 1)
        print("+ Confirm soft -> PLAY")
    else:
        print("! Confirm pattern miss")

s = s.replace(
    "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.CHAR; _play_bgm(\"menu\")",
    "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")",
)
s = s.replace(
    "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.CHAR",
    "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")",
)

p.write_text(s, encoding="utf-8")
text = p.read_text()
assert "Mode.INTRO" in text
assert "8bit_war_theme (1).mp3" in text or "bgm_menu" in text
assert "_start_stage(preview)" in text
print("main.gd lines", len(text.splitlines()))
print("restore_main_bgm OK")
PY
