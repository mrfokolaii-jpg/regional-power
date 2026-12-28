#!/usr/bin/env python3
# Inject procedural walk bob + punch lean into main.gd if missing
from pathlib import Path
p = Path('godot/scripts/main.gd')
t = p.read_text(encoding='utf-8')
if 'walk_phase' in t:
    print('walk already present')
    raise SystemExit(0)
t = t.replace(
    'var move_x: float = 0.0\n',
    'var move_x: float = 0.0\nvar walk_phase: float = 0.0\nvar punch_lean: float = 0.0\n',
    1,
)
old = '''	if move_x > 0.12: facing = 1.0
	elif move_x < -0.12: facing = -1.0
'''
new = '''	if move_x > 0.12: facing = 1.0
	elif move_x < -0.12: facing = -1.0
	if absf(move_x) > 0.08 and on_ground:
		walk_phase += dt * (8.0 + absf(move_x) * 6.0)
	else:
		walk_phase = lerpf(walk_phase, 0.0, minf(1.0, dt * 6.0))
	if punch_lean > 0.0:
		punch_lean = maxf(0.0, punch_lean - dt * 4.0)
'''
if old in t:
    t = t.replace(old, new, 1)
    print('play loop patched')
old2 = '_draw_fighter(px, py, GameState.CHAR_COLORS[GameState.selected_char], facing > 0, 1.25, weapon > 0, GameState.selected_char)'
new2 = '''var bob_y: float = sin(walk_phase) * 6.0 if absf(move_x) > 0.08 else 0.0
	var lean_x: float = facing * punch_lean * 12.0
	_draw_fighter(px + lean_x, py + bob_y, GameState.CHAR_COLORS[GameState.selected_char], facing > 0, 1.25, weapon > 0, GameState.selected_char)'''
if old2 in t:
    t = t.replace(old2, new2, 1)
    print('draw patched')
t = t.replace(
    'func _punch() -> void:\n\tif punch_cd > 0.0: return\n\tpunch_cd = 0.2\n',
    'func _punch() -> void:\n\tif punch_cd > 0.0: return\n\tpunch_cd = 0.2\n\tpunch_lean = 1.0\n',
    1,
)
t = t.replace(
    'func _kick() -> void:\n\tif kick_cd > 0.0: return\n\tkick_cd = 0.3\n',
    'func _kick() -> void:\n\tif kick_cd > 0.0: return\n\tkick_cd = 0.3\n\tpunch_lean = 1.2\n',
    1,
)
t = t.replace('Regional Power', 'شورش به کشور')
p.write_text(t, encoding='utf-8')
print('done', p.stat().st_size)
