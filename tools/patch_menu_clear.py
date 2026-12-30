#!/usr/bin/env python3
"""Clear menu overlay, remove right portrait, fix start->char select."""
from pathlib import Path
MAIN = Path("godot/scripts/main.gd")
src = MAIN.read_text(encoding="utf-8")

old_menu = '''func _draw_menu() -> void:
\tvar vs := get_viewport_rect().size
\tif ui_menu != null:
\t\tdraw_texture_rect(ui_menu, Rect2(Vector2.ZERO, vs), false)
\t\tdraw_rect(Rect2(0, 0, vs.x, vs.y), Color(0, 0, 0, 0.35))
\telse:
\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.03, 0.05, 0.09))
\tdraw_rect(Rect2(36, 36, vs.x - 72, vs.y - 72), Color(0, 0, 0, 0.55))
\tdraw_string(ThemeDB.fallback_font, Vector2(64, 100), "شورش به کشور", HORIZONTAL_ALIGNMENT_LEFT, -1, 42, Color(0.86, 0.72, 0.31))
\tdraw_string(ThemeDB.fallback_font, Vector2(64, 140), "داستان پاک‌سازی ۱۰۰ شهر", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(0.7, 0.75, 0.8))
\tdraw_string(ThemeDB.fallback_font, Vector2(64, 175), "پیشرفت %d/100    XP %d" % [GameState.unlocked_stage, GameState.xp], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(0.7, 0.75, 0.8))
\tvar ci := GameState.selected_char
\t_draw_fighter(vs.x - 160, vs.y * 0.55, GameState.CHAR_COLORS[ci], true, 2.2, false, ci)
\tvar name := "%d — %s" % [preview, StageDB.get_stage(preview).get("fa", "شهر")]
\tvar lock := preview > GameState.unlocked_stage
\tdraw_string(ThemeDB.fallback_font, Vector2(64, 240), name + (" [قفل]" if lock else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color.GRAY if lock else Color.WHITE)
\t_btn(Rect2(vs.x * 0.05, vs.y - 120, 130, 52), "قبلی")
\t_btn(Rect2(vs.x * 0.25, vs.y - 120, 150, 52), "شخصیت")
\t_btn(Rect2(vs.x * 0.48, vs.y - 120, 160, 52), "قفل" if lock else "شروع")
\t_btn(Rect2(vs.x * 0.72, vs.y - 120, 130, 52), "بعدی")'''

new_menu = '''func _draw_menu() -> void:
\tvar vs := get_viewport_rect().size
\t# Transparent menu: full cinematic image, no dark overlay, no extra portrait
\tif ui_menu != null:
\t\tdraw_texture_rect(ui_menu, Rect2(Vector2.ZERO, vs), false)
\telse:
\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.03, 0.05, 0.09))
\t# Light progress only (no dark panels, no fighter on the right)
\tvar lock := preview > GameState.unlocked_stage
\tdraw_string(ThemeDB.fallback_font, Vector2(24, 36), "مرحله %d/100" % preview, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1, 1, 1, 0.9))
\tif lock:
\t\tdraw_string(ThemeDB.fallback_font, Vector2(24, 58), "قفل", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 0.4, 0.4))
\t# Bottom buttons — larger hit areas matching the art
\t_btn(Rect2(vs.x * 0.04, vs.y - 100, 140, 56), "قبلی")
\t_btn(Rect2(vs.x * 0.22, vs.y - 100, 160, 56), "شخصیت")
\t_btn(Rect2(vs.x * 0.45, vs.y - 100, 160, 56), "شروع")
\t_btn(Rect2(vs.x * 0.70, vs.y - 100, 140, 56), "بعدی")'''

if old_menu in src:
    src = src.replace(old_menu, new_menu, 1)
    print("+ menu clear")
else:
    # softer: remove dark overlays and fighter draw
    src = src.replace(
        "draw_rect(Rect2(0, 0, vs.x, vs.y), Color(0, 0, 0, 0.35))",
        "# no dark overlay",
        1,
    )
    src = src.replace(
        "draw_rect(Rect2(36, 36, vs.x - 72, vs.y - 72), Color(0, 0, 0, 0.55))",
        "# no dark panel",
        1,
    )
    src = src.replace(
        "_draw_fighter(vs.x - 160, vs.y * 0.55, GameState.CHAR_COLORS[ci], true, 2.2, false, ci)",
        "# no extra portrait",
        1,
    )
    print("+ menu soft patch")

# Start always opens character select first (then user confirms and can start stage from menu)
old_start = '''elif pos.x > vs.x * 0.48 and pos.x < vs.x * 0.48 + 160:
\t\t\t\t\tif not char_confirmed: mode = Mode.CHAR; _toast("اول مبارز را انتخاب کن")
\t\t\t\t\telif preview <= GameState.unlocked_stage: _start_stage(preview)'''

new_start = '''elif pos.x > vs.x * 0.40 and pos.x < vs.x * 0.65:
\t\t\t\t\t# شروع → اول انتخاب مبارز
\t\t\t\t\tmode = Mode.CHAR'''

if old_start in src:
    src = src.replace(old_start, new_start, 1)
    print("+ start opens char")
else:
    # broader match
    if "_start_stage(preview)" in src and "Mode.MENU" in src:
        src = src.replace(
            "elif preview <= GameState.unlocked_stage: _start_stage(preview)",
            "mode = Mode.CHAR  # شروع → انتخاب مبارز",
            1,
        )
        print("+ start soft")

# Expand menu button hit zones in input
old_zones = '''if pos.y > vs.y - 120 and pos.y < vs.y - 68:
\t\t\t\tif pos.x > vs.x * 0.05 and pos.x < vs.x * 0.05 + 130: preview = maxi(1, preview - 1)
\t\t\t\telif pos.x > vs.x * 0.25 and pos.x < vs.x * 0.25 + 150: mode = Mode.CHAR
\t\t\t\telif pos.x > vs.x * 0.48 and pos.x < vs.x * 0.48 + 160:'''

new_zones = '''if pos.y > vs.y - 110 and pos.y < vs.y - 40:
\t\t\t\tif pos.x > vs.x * 0.04 and pos.x < vs.x * 0.18: preview = maxi(1, preview - 1)
\t\t\t\telif pos.x > vs.x * 0.20 and pos.x < vs.x * 0.40: mode = Mode.CHAR
\t\t\t\telif pos.x > vs.x * 0.40 and pos.x < vs.x * 0.65:'''

if old_zones in src:
    src = src.replace(old_zones, new_zones, 1)
    print("+ hit zones")

# next button zone
src = src.replace(
    "elif pos.x > vs.x * 0.72 and pos.x < vs.x * 0.72 + 130: preview = mini(100, preview + 1)",
    "elif pos.x > vs.x * 0.65 and pos.x < vs.x * 0.92: preview = mini(100, preview + 1)",
    1,
)

# After char confirm, if they pressed start path, allow going to play from menu start only after confirm
# Change: after تأیید on char select, if coming from start intent, stay MENU — user taps شروع again to play
# Better UX: بعد از تأیید، مستقیم وارد مرحله شود optional — user said start opens char first, so:
# After تأیید → MENU; then شروع when char_confirmed → start stage
old_confirm = "GameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU"
if old_confirm in src:
    src = src.replace(
        old_confirm,
        "GameState.save(); char_confirmed = true; _stop_intro_video(); mode = Mode.MENU",  # keep
        1,
    )

# When start and already confirmed → play
# Re-add: if the start zone sets mode CHAR always, we need second path
# Fix start zone to:
# if not char_confirmed: CHAR else start stage
import re
src2, n = re.subn(
    r"elif pos\.x > vs\.x \* 0\.40 and pos\.x < vs\.x \* 0\.65:\n\t\t\t\t\t# شروع → اول انتخاب مبارز\n\t\t\t\t\tmode = Mode\.CHAR",
    "elif pos.x > vs.x * 0.40 and pos.x < vs.x * 0.65:\n\t\t\t\t\tif not char_confirmed:\n\t\t\t\t\t\tmode = Mode.CHAR\n\t\t\t\t\telif preview <= GameState.unlocked_stage:\n\t\t\t\t\t\t_start_stage(preview)\n\t\t\t\t\telse:\n\t\t\t\t\t\t_toast(\"قفل\")",
    src,
    count=1,
)
if n:
    src = src2
    print("+ start confirm logic")

MAIN.write_text(src, encoding="utf-8")
print("patch_menu_clear done")
