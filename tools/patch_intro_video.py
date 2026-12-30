#!/usr/bin/env python3
"""Wire animated intro video + BGM into main.gd"""
import os
MAIN = "godot/scripts/main.gd"
with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()

if "_play_intro_video" in src:
    print("already")
    raise SystemExit(0)

# Expand enum
src = src.replace(
    "enum Mode { MENU, CHAR, PLAY, RESULT }",
    "enum Mode { INTRO, MENU, CHAR, PLAY, RESULT }",
    1,
)

# vars
if "var intro_done" not in src:
    src = src.replace(
        "var char_confirmed: bool = false",
        "var char_confirmed: bool = false\nvar intro_done: bool = false\nvar intro_t: float = 0.0\nvar intro_vp: VideoStreamPlayer = null\nvar bgm: AudioStreamPlayer = null",
        1,
    )

# Replace _ready body start mode
old_ready = '''func _ready() -> void:
\t_load_char_textures()
\t_load_ui()
\tstages = StageDB.all()
\tpreview = GameState.unlocked_stage
\tstick_center = Vector2(120, 600)
\tstick_knob = stick_center
\t_layout_buttons()
\t# Always force character select first session
\tmode = Mode.CHAR
\tset_process(true)
\tset_process_input(true)'''

new_ready = '''func _ready() -> void:
\t_load_char_textures()
\t_load_ui()
\tstages = StageDB.all()
\tpreview = GameState.unlocked_stage
\tstick_center = Vector2(120, 600)
\tstick_knob = stick_center
\t_layout_buttons()
\tintro_vp = get_node_or_null("IntroVideo") as VideoStreamPlayer
\tbgm = get_node_or_null("BGM") as AudioStreamPlayer
\t_start_bgm()
\t# First screen: animated intro video (not static image)
\tmode = Mode.INTRO
\t_play_intro_video()
\tset_process(true)
\tset_process_input(true)

func _play_intro_video() -> void:
\tintro_t = 0.0
\tintro_done = false
\tif intro_vp == null:
\t\tintro_vp = get_node_or_null("IntroVideo") as VideoStreamPlayer
\tif intro_vp == null:
\t\t# Create player at runtime if scene missing node
\t\tintro_vp = VideoStreamPlayer.new()
\t\tintro_vp.name = "IntroVideo"
\t\tintro_vp.expand = true
\t\tintro_vp.z_index = -10
\t\tadd_child(intro_vp)
\tvar vs := get_viewport_rect().size
\tintro_vp.size = vs
\tintro_vp.position = Vector2.ZERO
\tvar loaded := false
\tfor p in ["res://assets/ui/menu_intro.ogv", "res://assets/ui/menu_intro_full.ogv", "res://assets/ui/menu_intro.webm"]:
\t\tif ResourceLoader.exists(p):
\t\t\tintro_vp.stream = load(p)
\t\t\tloaded = true
\t\t\tbreak
\tif not loaded and FileAccess.file_exists("res://assets/ui/menu_intro_full.mp4"):
\t\t# Godot may not play mp4 on all platforms; still try
\t\tvar st = load("res://assets/ui/menu_intro_full.mp4")
\t\tif st:
\t\t\tintro_vp.stream = st
\t\t\tloaded = true
\tif loaded and intro_vp.stream:
\t\tintro_vp.visible = true
\t\tintro_vp.play()
\telse:
\t\t# fallback: static menu frame then go char
\t\tif intro_vp:
\t\t\tintro_vp.visible = false
\t\tintro_done = true
\t\tmode = Mode.CHAR

func _stop_intro_video() -> void:
\tif intro_vp:
\t\tintro_vp.stop()
\t\tintro_vp.visible = false
\tintro_done = true

func _start_bgm() -> void:
\tif bgm == null:
\t\tbgm = get_node_or_null("BGM") as AudioStreamPlayer
\tif bgm == null:
\t\tbgm = AudioStreamPlayer.new()
\t\tbgm.name = "BGM"
\t\tbgm.volume_db = -6.0
\t\tadd_child(bgm)
\t# CC0 action loop — NOT Sega Streets of Rage OST (copyright)
\tfor p in ["res://assets/audio/bgm_action.ogg", "res://assets/audio/bgm.ogg"]:
\t\tif ResourceLoader.exists(p):
\t\t\tvar stream = load(p)
\t\t\tif stream:
\t\t\t\tif stream is AudioStream:
\t\t\t\t\t# loop if possible
\t\t\t\t\tif stream.has_method("set_loop"):
\t\t\t\t\t\tstream.set_loop(true)
\t\t\t\t\telif "loop" in stream:
\t\t\t\t\t\tstream.loop = true
\t\t\t\tbgm.stream = stream
\t\t\t\tbgm.play()
\t\t\treturn

func _draw_intro() -> void:
\tvar vs := get_viewport_rect().size
\t# Video draws itself via VideoStreamPlayer node; overlay hint
\tif intro_vp == null or not intro_vp.is_playing():
\t\tif ui_menu != null:
\t\t\tdraw_texture_rect(ui_menu, Rect2(Vector2.ZERO, vs), false)
\t\telse:
\t\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.02, 0.03, 0.06))
\tdraw_rect(Rect2(0, vs.y - 70, vs.x, 70), Color(0, 0, 0, 0.55))
\tdraw_string(ThemeDB.fallback_font, Vector2(vs.x * 0.5 - 120, vs.y - 30), "بزن تا ادامه — ورودی انیمیشنی", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(0.95, 0.9, 0.7))'''

if old_ready in src:
    src = src.replace(old_ready, new_ready, 1)
    print("+ ready/intro")
else:
    print("! ready block mismatch")

# process: intro timeout
if "mode == Mode.INTRO" not in src:
    src = src.replace(
        "if mode == Mode.PLAY:\n\t\t_update_play(dt)",
        "if mode == Mode.INTRO:\n\t\tintro_t += dt\n\t\tif intro_vp and intro_vp.stream and not intro_vp.is_playing() and intro_t > 1.0:\n\t\t\t_stop_intro_video()\n\t\t\tmode = Mode.CHAR\n\t\telif intro_t > 18.0:\n\t\t\t_stop_intro_video()\n\t\t\tmode = Mode.CHAR\n\tif mode == Mode.PLAY:\n\t\t_update_play(dt)",
        1,
    )
    print("+ process intro")

# draw match
src = src.replace(
    "match mode:\n\t\tMode.MENU: _draw_menu()\n\t\tMode.CHAR: _draw_char()",
    "match mode:\n\t\tMode.INTRO: _draw_intro()\n\t\tMode.MENU: _draw_menu()\n\t\tMode.CHAR: _draw_char()",
    1,
)

# input: skip intro on tap
if "Mode.INTRO:" not in src.split("match mode:")[-1] if False else True:
    old_in = "match mode:\n\t\tMode.MENU:"
    new_in = "match mode:\n\t\tMode.INTRO:\n\t\t\t_stop_intro_video()\n\t\t\tmode = Mode.CHAR\n\t\tMode.MENU:"
    if old_in in src and "Mode.INTRO:" not in src[src.find("_on_down"):src.find("_on_down")+800]:
        src = src.replace(old_in, new_in, 1)
        print("+ input intro skip")

# When leaving CHAR, keep video stopped
src = src.replace(
    "char_confirmed = true\n\t\t\t\tmode = Mode.MENU",
    "char_confirmed = true\n\t\t\t\t_stop_intro_video()\n\t\t\t\tmode = Mode.MENU",
    1,
)

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("patch_intro_video.py done")
