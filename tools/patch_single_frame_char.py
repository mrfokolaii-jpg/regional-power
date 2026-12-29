#!/usr/bin/env python3
"""Draw only ONE frame from horizontal sprite strip (not whole sheet)."""
import os

MAIN = "godot/scripts/main.gd"
if not os.path.isfile(MAIN):
    raise SystemExit(0)
with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()

# Replace texture draw block inside _draw_fighter to crop 1 of N frames
old = '''\t# High-quality sprite for playable characters
\tif style >= 0 and style < char_tex.size() and char_tex[style] != null:
\t\tvar tex: Texture2D = char_tex[style]
\t\tvar th: float = 150.0 * s
\t\tvar tw: float = th * float(tex.get_width()) / float(maxi(1, tex.get_height()))
\t\tvar dest := Rect2(x - tw * 0.5, y - th, tw, th)
\t\tdraw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.25))
\t\tif face_right:
\t\t\tdraw_texture_rect(tex, dest, false)
\t\telse:
\t\t\tdraw_set_transform(Vector2(x, 0), 0, Vector2(-1, 1))
\t\t\tdraw_texture_rect(tex, Rect2(-tw * 0.5, y - th, tw, th), false)
\t\t\tdraw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
\t\treturn'''

new = '''\t# ONE frame from sprite sheet (horizontal strip)
\tif style >= 0 and style < char_tex.size() and char_tex[style] != null:
\t\tvar tex: Texture2D = char_tex[style]
\t\tvar tw0: int = tex.get_width()
\t\tvar th0: int = tex.get_height()
\t\t# detect frames: if much wider than tall, treat as strip
\t\tvar frames: int = 1
\t\tif tw0 > th0 * 2:
\t\t\tframes = clampi(int(round(float(tw0) / float(th0))), 2, 12)
\t\tvar fw: int = tw0 / frames
\t\tvar frame_i: int = 0
\t\tif absf(move_x) > 0.1 and style == GameState.selected_char:
\t\t\tframe_i = int(Time.get_ticks_msec() / 120) % frames
\t\tvar src_r := Rect2(frame_i * fw, 0, fw, th0)
\t\tvar th: float = 150.0 * s
\t\tvar tw: float = th * float(fw) / float(maxi(1, th0))
\t\tvar dest := Rect2(x - tw * 0.5, y - th, tw, th)
\t\tdraw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.28))
\t\tif face_right:
\t\t\tdraw_texture_rect_region(tex, dest, src_r)
\t\telse:
\t\t\tdraw_set_transform(Vector2(x, 0), 0, Vector2(-1, 1))
\t\t\tdraw_texture_rect_region(tex, Rect2(-tw * 0.5, y - th, tw, th), src_r)
\t\t\tdraw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
\t\treturn'''

if old in src:
    src = src.replace(old, new)
    print("+ single frame crop")
elif "draw_texture_rect_region" in src:
    print("= already single frame")
else:
    # looser: if draw_texture_rect(tex, dest appears for chars
    if "draw_texture_rect(tex, dest, false)" in src:
        src = src.replace(
            "var tw: float = th * float(tex.get_width()) / float(maxi(1, tex.get_height()))",
            "var tw0: int = tex.get_width()\n\t\tvar th0: int = tex.get_height()\n\t\tvar frames: int = 1\n\t\tif tw0 > th0 * 2:\n\t\t\tframes = clampi(int(round(float(tw0) / float(th0))), 2, 12)\n\t\tvar fw: int = tw0 / frames\n\t\tvar frame_i: int = 0\n\t\tif absf(move_x) > 0.1 and style == GameState.selected_char:\n\t\t\tframe_i = int(Time.get_ticks_msec() / 120) % frames\n\t\tvar src_r := Rect2(frame_i * fw, 0, fw, th0)\n\t\tvar tw: float = th * float(fw) / float(maxi(1, th0))",
        )
        src = src.replace(
            "draw_texture_rect(tex, dest, false)",
            "draw_texture_rect_region(tex, dest, src_r)",
            1,
        )
        src = src.replace(
            "draw_texture_rect(tex, Rect2(-tw * 0.5, y - th, tw, th), false)",
            "draw_texture_rect_region(tex, Rect2(-tw * 0.5, y - th, tw, th), src_r)",
            1,
        )
        print("+ single frame via loose replace")
    else:
        print("! fighter texture block not found")

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("patch_single_frame_char.py done")
