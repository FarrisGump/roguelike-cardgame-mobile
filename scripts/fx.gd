extends Node2D
## Awakening effects around the alien, drawn as crisp pixels.
## Put one instance behind the sprite (layer = "back") and one in front (layer = "front").
##   back:  light pillar, ground glow, far half of the orbiting orbs
##   front: near half of the orbs, shockwaves, spark bursts

var _clock := 0.0   # own clock (not wall time) so animation also works in movie capture

@export_enum("back", "front") var layer := "back"

var ramp: Array = [Color("0f4a3c"), Color("18a058"), Color("5ee06a"), Color("ff8fb1"), Color("e8ffd8")]
var power := 0.0            ## 0..1, how awakened the alien is
var reduced_motion := false

var _shocks: Array = []     # {age}
var _sparks: Array = []     # {pos, vel, life, age, col}
const GROUND_Y := 30.0      # feet, relative to the sprite centre

func shockwave() -> void:
	_shocks.append({"age": 0.0})

func spark_burst(count: int = 40, origin := Vector2(0, 4)) -> void:
	if reduced_motion:
		count = int(count / 3.0)
	for i in count:
		var ang := randf() * TAU
		var spd := randf_range(25.0, 70.0)
		_sparks.append({"pos": origin, "vel": Vector2(cos(ang), sin(ang) * 0.8 - 0.4) * spd,
			"life": randf_range(0.5, 1.2), "age": 0.0, "col": ramp[randi_range(2, 4)]})

func _process(delta: float) -> void:
	_clock += delta
	for s in _shocks:
		s.age += delta
	_shocks = _shocks.filter(func(s): return s.age < 1.1)
	for p in _sparks:
		p.age += delta
		p.vel.y += 60.0 * delta
		p.vel *= 0.97
		p.pos += p.vel * delta
	_sparks = _sparks.filter(func(p): return p.age < p.life)
	queue_redraw()

func _px(p: Vector2, c: Color) -> void:
	draw_rect(Rect2(Vector2(round(p.x), round(p.y)), Vector2.ONE), c)

func _draw() -> void:
	var t := _clock
	if layer == "back":
		_draw_pillar(t)
		_draw_ground(t)
	_draw_orbs(t)
	if layer == "front":
		_draw_shocks()
		for p in _sparks:
			var a: float = 1.0 - p.age / p.life
			_px(p.pos, Color(p.col, a))

func _draw_pillar(t: float) -> void:
	if power <= 0.01:
		return
	var vp := get_viewport_rect().size
	var top := -global_position.y - 4.0
	var w := (7.0 + 2.0 * sin(t * 5.0)) * power
	for y in range(int(top), int(GROUND_Y)):
		var yy := float(y)
		var wob := sin(yy * 0.35 + t * 6.0) * 1.2
		var half := w + wob
		for x in range(int(-half - 3), int(half + 4)):
			var dx := absf(float(x)) - half
			var c: Color
			if dx <= -3.0:
				c = Color(ramp[4], 0.55 * power)
			elif dx <= 0.0:
				c = Color(ramp[3], 0.45 * power)
			elif dx <= 3.0:
				if (x + y) % 2 != 0:
					continue
				c = Color(ramp[2], 0.35 * power)
			else:
				continue
			draw_rect(Rect2(Vector2(x, yy), Vector2.ONE), c)

func _draw_ground(t: float) -> void:
	if power <= 0.01:
		return
	var rx := 30.0 + 2.0 * sin(t * 3.0)
	for y in range(-5, 6):
		for x in range(int(-rx - 1), int(rx + 2)):
			var d := pow(x / rx, 2.0) + pow(y / 5.0, 2.0)
			if d > 1.0:
				continue
			var c: Color = ramp[4] if d < 0.25 else (ramp[3] if d < 0.6 else ramp[2])
			if d >= 0.6 and (x + y) % 2 != 0:
				continue
			draw_rect(Rect2(Vector2(x, GROUND_Y + y), Vector2.ONE), Color(c, 0.6 * power))

func _draw_orbs(t: float) -> void:
	if power <= 0.01:
		return
	var n := 7
	for i in n:
		var ang := t * 1.3 + TAU * i / n
		var depth := sin(ang)            # >0 is in front of the alien
		if (layer == "front") != (depth > 0.0):
			continue
		var p := Vector2(cos(ang) * 34.0, 2.0 + depth * 9.0 + sin(t * 2.0 + i) * 3.0) * power
		var col: Color = Chakras.color(i).lerp(Color.WHITE, 0.15)
		var big := depth > 0.3
		_px(p, Color.WHITE.lerp(col, 0.3))
		for o in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
			_px(p + o, col)
		if big:
			for o in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
				_px(p + o, Color(col, 0.6))
		# short trail
		for k in range(1, 4):
			var ta := ang - k * 0.09
			var tp := Vector2(cos(ta) * 34.0, 2.0 + sin(ta) * 9.0 + sin(t * 2.0 + i) * 3.0) * power
			_px(tp, Color(col, 0.5 - k * 0.12))

func _draw_shocks() -> void:
	for s in _shocks:
		var k: float = s.age / 1.1
		var r := lerpf(8.0, 70.0, 1.0 - pow(1.0 - k, 3.0))
		var a := 1.0 - k
		var n := int(TAU * r * 1.6) + 8
		var seen := {}
		for i in n:
			var th := TAU * i / n
			var p := Vector2(round(cos(th) * r), round(GROUND_Y + sin(th) * r * 0.22))
			if seen.has(p):
				continue
			seen[p] = true
			draw_rect(Rect2(p, Vector2.ONE), Color(ramp[4].lerp(ramp[2], k), a))
			if k < 0.5:
				draw_rect(Rect2(p + Vector2(0, -1), Vector2.ONE), Color(ramp[3], a * 0.6))
