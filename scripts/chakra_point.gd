extends Node2D
## A small pulsing glow on the body at the active chakra's position.

var _clock := 0.0   # own clock (not wall time) so animation also works in movie capture

var color := Color("4fe07a")

func _process(delta: float) -> void:
	_clock += delta
	queue_redraw()

func _draw() -> void:
	var t := _clock
	var pulse := 0.5 + 0.5 * sin(t * 3.0)
	var glow := Color(color, 0.35 + 0.35 * pulse)
	for o in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
		draw_rect(Rect2(o, Vector2.ONE), glow)
	if pulse > 0.6:
		for o in [Vector2(-2, 0), Vector2(2, 0), Vector2(0, -2), Vector2(0, 2)]:
			draw_rect(Rect2(o, Vector2.ONE), Color(color, 0.3))
	draw_rect(Rect2(Vector2.ZERO, Vector2.ONE), Color.WHITE.lerp(color, 0.3))
