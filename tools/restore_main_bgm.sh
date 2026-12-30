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

# --- BGM ---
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

# intro ends -> MENU (with buttons), not CHAR
for a, b in [
    ("_stop_intro_video(); mode = Mode.CHAR; _play_bgm(\"menu\")", "_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")"),
    ("_stop_intro_video(); mode = Mode.CHAR", "_stop_intro_video(); mode = Mode.MENU"),
    ("if intro_vp: intro_vp.visible = false\n\tmode = Mode.CHAR", "if intro_vp: intro_vp.visible = false\n\tmode = Mode.MENU"),
    ("Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.CHAR; _play_bgm(\"menu\")", "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")"),
    ("Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.CHAR", "Mode.INTRO:\n\t\t\t_stop_intro_video(); mode = Mode.MENU; _play_bgm(\"menu\")"),
]:
    s = s.replace(a, b)
s = re.sub(r"(elif intro_t > 18\.0:\n\t\t\t_stop_intro_video\(\); mode = Mode\.)CHAR", r"\1MENU", s)
s = re.sub(r"(if intro_vp and intro_vp\.stream and not intro_vp\.is_playing\(\) and intro_t > 1\.0:\n\t\t\t_stop_intro_video\(\); mode = Mode\.)CHAR", r"\1MENU", s)
print("+ intro -> MENU")

# Start on menu always opens character select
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

# --- CHAR select: no second button, hit only on green تأیید in image (bottom center) ---
old_char = '''\t\tMode.CHAR:
\t\t\tvar qw := vs.x / 4.0
\t\t\tif pos.y < vs.y - 60:
\t\t\t\tGameState.selected_char = int(clampf(pos.x / qw, 0, 3))
\t\t\tif pos.y > vs.y - 56 and pos.y < vs.y - 12 and pos.x > vs.x * 0.5 - 90 and pos.x < vs.x * 0.5 + 90:
\t\t\t\tGameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU; _play_bgm("menu")'''

new_char = '''\t\tMode.CHAR:
\t\t\tvar qw := vs.x / 4.0
\t\t\t# انتخاب یکی از ۴ کارت (نه روی نوار پایین)
\t\t\tif pos.y < vs.y * 0.82:
\t\t\t\tGameState.selected_char = int(clampf(floor(pos.x / qw), 0, 3))
\t\t\t# تأیید = دکمه سبز داخل عکس (وسط پایین)
\t\t\telif pos.y >= vs.y * 0.82 and pos.x >= vs.x * 0.35 and pos.x <= vs.x * 0.75:
\t\t\t\tGameState.save()
\t\t\t\tchar_confirmed = true
\t\t\t\t_stop_intro_video()
\t\t\t\t_start_stage(preview)'''

if old_char in s:
    s = s.replace(old_char, new_char, 1)
    print("+ CHAR one confirm + start")
else:
    # force replace any previous soft patches
    s2, n = re.subn(
        r"\t\tMode\.CHAR:\n(?:\t\t\t.*\n)+?(?=\t\tMode\.)",
        new_char + "\n",
        s,
        count=1,
    )
    if n:
        s = s2
        print("+ CHAR block forced")
    else:
        print("! CHAR block miss")

# _draw_char: فقط عکس + کادر انتخاب کوتاه؛ بدون دکمه تأیید اضافه
old_draw = '''func _draw_char() -> void:
\tvar vs := get_viewport_rect().size
\tif ui_char_select != null:
\t\tdraw_texture_rect(ui_char_select, Rect2(Vector2.ZERO, vs), false)
\t\tvar qw := vs.x / 4.0
\t\tvar sel := GameState.selected_char
\t\tdraw_rect(Rect2(sel * qw + 4, 4, qw - 8, vs.y - 8), Color(0.86, 0.72, 0.31, 0.9), false, 4.0)
\telse:
\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.04, 0.06, 0.12))
\t_btn(Rect2(vs.x * 0.5 - 90, vs.y - 56, 180, 44), "تأیید")'''

new_draw = '''func _draw_char() -> void:
\tvar vs := get_viewport_rect().size
\tif ui_char_select != null:
\t\tdraw_texture_rect(ui_char_select, Rect2(Vector2.ZERO, vs), false)
\t\tvar qw := vs.x / 4.0
\t\tvar sel := GameState.selected_char
\t\t# کادر فقط روی کارت، نه روی دکمه تأیید عکس
\t\tdraw_rect(Rect2(sel * qw + 6, 8, qw - 12, vs.y * 0.78), Color(0.95, 0.82, 0.25, 1.0), false, 5.0)
\telse:
\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.04, 0.06, 0.12))
\t\t_btn(Rect2(vs.x * 0.35, vs.y * 0.88, vs.x * 0.3, 48), "تأیید")'''

if old_draw in s:
    s = s.replace(old_draw, new_draw, 1)
    print("+ _draw_char no double btn")
else:
    # remove any _btn تأیید in _draw_char
    s = re.sub(
        r"(_draw_char\(\)[\s\S]*?)_btn\(Rect2\([^)]+\), \"تأیید\"\)",
        r"\1# confirm is on the photo only",
        s,
        count=1,
    )
    # shrink selection rect if full height
    s = s.replace(
        "draw_rect(Rect2(sel * qw + 4, 4, qw - 8, vs.y - 8), Color(0.86, 0.72, 0.31, 0.9), false, 4.0)",
        "draw_rect(Rect2(sel * qw + 6, 8, qw - 12, vs.y * 0.78), Color(0.95, 0.82, 0.25, 1.0), false, 5.0)",
        1,
    )
    print("+ _draw_char soft")

p.write_text(s, encoding="utf-8")
text = p.read_text()
assert "_start_stage(preview)" in text
assert "Mode.INTRO" in text
# should not have two confirm draws ideally
print("main.gd lines", len(text.splitlines()))
print("confirm hits:", text.count("_start_stage(preview)"))
print("restore OK — flow INTRO/MENU -> Start -> CHAR -> PLAY; one green confirm")
PY
