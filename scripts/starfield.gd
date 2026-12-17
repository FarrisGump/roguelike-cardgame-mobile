extends Node2D
## Twinkling 1px stars drawn straight into the low-res world viewport.

var _clock := 0.0   # own clock (not wall time) so animation also works in movie capture

@export var star_count := 70
var _stars: Array = []

func _ready() -> void:
	get_viewport().size_changed.connect(_generate)
	_generate()

func _generate() -> void:
	var size := get_viewport_rect().size
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	_stars.clear()
	for i in star_count:
		_stars.append({
			"pos": Vector2(rng.randi_range(0, int(size.x) - 1), rng.randi_range(0, int(size.y * 0.8))),
			"phase": rng.randf() * TAU,
			"speed": rng.randf_range(0.6, 2.0),
			"big": rng.randf() < 0.12,
		})

func _process(delta: float) -> void:
	_clock += delta
	queue_redraw()

func _draw() -> void:
	var t := _clock
	for s in _stars:
		var a: float = 0.35 + 0.65 * (0.5 + 0.5 * sin(t * s.speed + s.phase))
		var c := Color(0.85, 0.83, 1.0, a)
		draw_rect(Rect2(s.pos, Vector2.ONE), c)
		if s.big and a > 0.7:
			var c2 := Color(c, a * 0.45)
			for o in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
				draw_rect(Rect2(s.pos + o, Vector2.ONE), c2)
