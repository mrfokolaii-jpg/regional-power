#!/bin/bash
set -e
GOOD_URL="https://raw.githubusercontent.com/mrfokolaii-jpg/regional-power/c1dd8545a6d7679ec2ab9b81ff316a7a55159164/godot/scripts/main.gd"
mkdir -p godot/scripts
curl -fsSL -o godot/scripts/main.gd "$GOOD_URL"
python3 - <<'PY'
from pathlib import Path
p = Path("godot/scripts/main.gd")
s = p.read_text(encoding="utf-8")

# --- BGM paths for uploaded filenames ---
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

# --- After intro video: go to MENU (not CHAR) so user sees buttons ---
s = s.replace(
    "_stop_intro_video(); mode = Mode.CHAR; _play_bgm(\"menu\")",
    "_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")",
)
s = s.replace(
    "_stop_intro_video(); mode = Mode.CHAR",
    "_stop_intro_video(); mode = Mode.MENU",
)
# intro timeout / end paths that set CHAR without music line
import re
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
# _play_intro_video fallback when no video
s = s.replace(
    "if intro_vp: intro_vp.visible = false\n\tmode = Mode.CHAR",
    "if intro_vp: intro_vp.visible = false\n\tmode = Mode.MENU",
)
print("+ intro -> MENU")

# --- Start button: always open character select first ---
# Replace the start branch that may start stage if confirmed
old_start = '''\t\t\t\telif pos.x > vs.x * 0.40 and pos.x < vs.x * 0.65:
\t\t\t\t\tif not char_confirmed:
\t\t\t\t\t\tmode = Mode.CHAR; _play_bgm("menu")
\t\t\t\t\telif preview <= GameState.unlocked_stage:
\t\t\t\t\t\t_start_stage(preview)
\t\t\t\t\telse:
\t\t\t\t\t\t_toast("قفل")'''
new_start = '''\t\t\t\telif pos.x > vs.x * 0.40 and pos.x < vs.x * 0.65:
\t\t\t\t\t# شروع → همیشه اول انتخاب مبارز
\t\t\t\t\tmode = Mode.CHAR
\t\t\t\t\t_play_bgm("menu")'''
if old_start in s:
    s = s.replace(old_start, new_start, 1)
    print("+ Start -> CHAR")
else:
    # softer: any _start_stage from MENU start zone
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

# --- After character confirm: start the stage (not back to MENU) ---
old_confirm = 'GameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU; _play_bgm("menu")'
new_confirm = 'GameState.save(); char_confirmed = true; _stop_intro_video(); _start_stage(preview)'
if old_confirm in s:
    s = s.replace(old_confirm, new_confirm, 1)
    print("+ Confirm -> PLAY")
else:
    old_confirm2 = 'GameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU'
    if old_confirm2 in s:
        s = s.replace(old_confirm2, 'GameState.save(); char_confirmed = true; _stop_intro_video(); _start_stage(preview)', 1)
        print("+ Confirm soft -> PLAY")
    else:
        print("! Confirm pattern miss")

# Tap on intro goes to MENU with music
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
print("restore_main_bgm OK — flow: INTRO/MENU -> Start -> CHAR -> PLAY")
PY
