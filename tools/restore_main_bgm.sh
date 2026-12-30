#!/bin/bash
set -e
GOOD_URL="https://raw.githubusercontent.com/mrfokolaii-jpg/regional-power/c1dd8545a6d7679ec2ab9b81ff316a7a55159164/godot/scripts/main.gd"
mkdir -p godot/scripts

if command -v curl >/dev/null 2>&1; then
  curl -fsSL -o godot/scripts/main.gd "$GOOD_URL"
elif command -v python3 >/dev/null 2>&1; then
  python3 -c "import urllib.request; urllib.request.urlretrieve('$GOOD_URL', 'godot/scripts/main.gd')"
else
  echo "ERROR: need curl or python3"
  exit 1
fi

test -s godot/scripts/main.gd
grep -q Mode.INTRO godot/scripts/main.gd
echo "Downloaded main.gd ($(wc -c < godot/scripts/main.gd) bytes)"

python3 - <<'PY'
from pathlib import Path
import re
p = Path("godot/scripts/main.gd")
s = p.read_text(encoding="utf-8")

# BGM paths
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

# intro -> MENU
s = s.replace("_stop_intro_video(); mode = Mode.CHAR; _play_bgm(\"menu\")", "_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")")
s = s.replace("_stop_intro_video(); mode = Mode.CHAR", "_stop_intro_video(); mode = Mode.MENU")
s = re.sub(r"(elif intro_t > 18\.0:\n\t\t\t_stop_intro_video\(\); mode = Mode\.)CHAR", r"\1MENU", s)
s = re.sub(r"(if intro_vp and intro_vp\.stream and not intro_vp\.is_playing\(\) and intro_t > 1\.0:\n\t\t\t_stop_intro_video\(\); mode = Mode\.)CHAR", r"\1MENU", s)
s = s.replace("if intro_vp: intro_vp.visible = false\n\tmode = Mode.CHAR", "if intro_vp: intro_vp.visible = false\n\tmode = Mode.MENU")
s = s.replace("Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.CHAR; _play_bgm(\"menu\")", "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")")
s = s.replace("Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.CHAR", "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")")
print("+ intro -> MENU")

# Start -> CHAR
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

# Replace entire Mode.CHAR input block with large confirm hit zone
old_char = '''\t\tMode.CHAR:
\t\t\tvar qw := vs.x / 4.0
\t\t\tif pos.y < vs.y - 60:
\t\t\t\tGameState.selected_char = int(clampf(pos.x / qw, 0, 3))
\t\t\tif pos.y > vs.y - 56 and pos.y < vs.y - 12 and pos.x > vs.x * 0.5 - 90 and pos.x < vs.x * 0.5 + 90:
\t\t\t\tGameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU; _play_bgm("menu")'''

new_char = '''\t\tMode.CHAR:
\t\t\tvar qw := vs.x / 4.0
\t\t\t# انتخاب کاراکتر از چهار ستون (بالای نوار پایین)
\t\t\tif pos.y < vs.y - 120:
\t\t\t\tGameState.selected_char = int(clampf(floor(pos.x / qw), 0, 3))
\t\t\t# تأیید: کل نوار پایین صفحه (دکمه سبز عکس + دکمه کد)
\t\t\telif pos.y >= vs.y - 120:
\t\t\t\tGameState.save()
\t\t\t\tchar_confirmed = true
\t\t\t\t_stop_intro_video()
\t\t\t\t_start_stage(preview)'''

if old_char in s:
    s = s.replace(old_char, new_char, 1)
    print("+ CHAR confirm big hit + start stage")
else:
    # softer replace of confirm line only
    if "mode = Mode.MENU; _play_bgm(\"menu\")" in s and "char_confirmed = true" in s:
        s = s.replace(
            "GameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")",
            "GameState.save(); char_confirmed = true; _stop_intro_video(); _start_stage(preview)",
            1,
        )
        # expand y hit
        s = s.replace(
            "if pos.y > vs.y - 56 and pos.y < vs.y - 12 and pos.x > vs.x * 0.5 - 90 and pos.x < vs.x * 0.5 + 90:",
            "if pos.y >= vs.y - 120:",
            1,
        )
        print("+ CHAR soft confirm fix")
    else:
        print("! CHAR block miss")

# Bigger confirm button draw
s = s.replace(
    '_btn(Rect2(vs.x * 0.5 - 90, vs.y - 56, 180, 44), "تأیید")',
    '_btn(Rect2(vs.x * 0.2, vs.y - 100, vs.x * 0.6, 80), "تأیید")',
    1,
)
print("+ bigger تأیید button")

p.write_text(s, encoding="utf-8")
text = p.read_text()
assert "Mode.INTRO" in text
assert "_start_stage(preview)" in text
assert "pos.y >= vs.y - 120" in text or "pos.y > vs.y - 120" in text or "_start_stage(preview)" in text
print("main.gd lines", len(text.splitlines()))
print("restore_main_bgm OK")
PY
