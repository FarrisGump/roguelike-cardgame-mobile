extends Node2D
## Pixel layer of the fight (inside the SubViewport, 1 unit = 1 art pixel):
## background, the two fighters, HP bars, intent icons and every card's effect.
## Each card has its own effect: stomp (rock chips + hop), bedrock (stone slabs rise),
## quake (gold crack runs along the ground, rocks burst under the enemy), stillness (mint calm rings).

const INK := Color("1b1733")
const HPC := [Color("6b2042"), Color("d9577a"), Color("ffb3c1")]
const BLK := [Color("24447a"), Color("5f9ee8"), Color("bfe0ff")]
const MINT := [Color("1f6b5c"), Color("4fd6a8"), Color("b8ffe0")]
const GOLD := [Color("7a4f1f"), Color("f2c35b"), Color("fff0b8")]
const ROCK := [Color("4a1030"), Color("a01c3c"), Color("e8303a"), Color("ff6a3d"), Color("ff9e4f"), Color("ffd27a"), Color("fff3c4")]

@onready var bg: Sprite2D = $Bg
@onready var alien: Sprite2D = $Alien
@onready var enemy: Sprite2D = $Enemy

const BAR_UP := 70.0      # HP bars float above the heads, clear of the hand
const INTENT_UP := 96.0
var ground_y := 440.0
var world_size := Vector2(360, 640)

# fighter state shown in the pixel layer (fight.gd keeps these updated)
var alien_hp := Vector2(70, 70)
var enemy_hp := Vector2(30, 30)
var alien_block := 0
var enemy_block := 0
var bars_visible := false
var intent := ""           # "attack" / "block" / "multi"

var _parts: Array = []     # {p, v, life, max, col, s, g}
var _rings: Array = []     # {c, r, speed, life, col}
var _cracks: Array = []    # {a, b, t, dur, life, pts}
var _slabs: Array = []     # {x, t, life}
var _shake := 0.0
var _clock := 0.0

func _process(delta: float) -> void:
	_clock += delta
	for p in _parts:
		p.life -= delta
		p.v.y += p.g * delta
		p.p += p.v * delta
	_parts = _parts.filter(func(p): return p.life > 0.0)
	for r in _rings:
		r.life -= delta
		r.r += r.speed * delta
	_rings = _rings.filter(func(r): return r.life > 0.0)
	for c in _cracks:
		c.t += delta
	_cracks = _cracks.filter(func(c): return c.t < c.dur + c.life)
	for s in _slabs:
		s.t += delta
	_slabs = _slabs.filter(func(s): return s.t < s.life)
	if _shake > 0.0 and not Settings.reduced_motion and Settings.screen_shake:
		_shake = maxf(0.0, _shake - delta * 14.0)
		position = Vector2(randi_range(-1, 1), randi_range(-1, 1)) * ceilf(_shake)
	else:
		position = Vector2.ZERO
	queue_redraw()

func shake(amount: float) -> void:
	_shake = maxf(_shake, amount)

# ---------- effects ----------
func burst(at: Vector2, n: int, cols: Array, speed := 60.0, up := 1.0, g := 160.0, s := 1) -> void:
	for i in n:
		var a := randf_range(-PI, 0.0) if up > 0.0 else randf_range(0, TAU)
		var sp := randf_range(0.3, 1.0) * speed
		_parts.append({"p": at, "v": Vector2(cos(a), sin(a)) * sp, "life": randf_range(0.35, 0.8), "col": cols.pick_random(), "s": s if randf() < 0.6 else s + 1, "g": g})

func ring(at: Vector2, col: Color, speed := 40.0, life := 0.7, r0 := 4.0) -> void:
	_rings.append({"c": at, "r": r0, "speed": speed, "life": life, "max": life, "col": col})

func crack(a: Vector2, b: Vector2, dur := 0.3) -> void:
	var pts: Array = []
	var x := a.x
	var y := 0.0
	while x <= b.x:
		pts.append(Vector2(roundf(x), roundf(a.y + y)))
		x += 1.0
		if randf() < 0.35:
			y = clampf(y + [-1.0, 1.0].pick_random(), -2.0, 3.0)
	_cracks.append({"a": a, "b": b, "t": 0.0, "dur": dur, "life": 0.7, "pts": pts})

func slabs(x: float) -> void:
	for i in 3:
		_slabs.append({"x": x + 20.0 + i * 0.0, "i": i, "t": -i * 0.08, "life": 0.9})

# ---------- drawing ----------
func _draw() -> void:
	# soft contact shadows under the fighters
	for f in [alien, enemy]:
		if f.visible:
			var cx := roundf(f.position.x)
			for x in range(-13, 14):
				if absi(x) < 11 or (x + int(cx)) % 2 == 0:
					draw_rect(Rect2(cx + x, ground_y, 1, 1), Color(0.106, 0.09, 0.2, 0.55))
	for s in _slabs:
		var t: float = clampf(s.t / 0.15, 0.0, 1.0)
		var fade: float = 1.0 - clampf((s.t - 0.6) / 0.3, 0.0, 1.0)
		if s.t < 0.0 or fade <= 0.0:
			continue
		var w: int = 26 - s.i * 6
		var h := 6
		var top: float = ground_y - (s.i + 1) * (h + 1) * t
		var r := Rect2(roundf(s.x - w / 2.0), roundf(top), w, h)
		draw_rect(r.grow(1), Color(INK, fade))
		draw_rect(r, Color(ROCK[3 + s.i], fade))
		draw_rect(Rect2(r.position, Vector2(w, 1)), Color(ROCK[5], fade))
		draw_rect(Rect2(r.position.x + w - 3, r.position.y + 1, 3, h - 1), Color(ROCK[2], fade))
	for c in _cracks:
		var n: int = int(c.pts.size() * clampf(c.t / c.dur, 0.0, 1.0))
		var fade: float = 1.0 - clampf((c.t - c.dur) / c.life, 0.0, 1.0)
		for i in n:
			var p: Vector2 = c.pts[i]
			draw_rect(Rect2(p.x, p.y - 1, 1, 3), Color(INK, fade))
			draw_rect(Rect2(p.x, p.y, 1, 1), Color(ROCK[6] if i > n - 6 else ROCK[5], fade))
	for r in _rings:
		var a: float = r.life / r.max
		var rr: float = r.r
		var steps := int(rr * 6.0) + 8
		for i in steps:
			var ang := TAU * i / steps
			var p := Vector2(r.c.x + cos(ang) * rr, r.c.y + sin(ang) * rr * 0.45)
			draw_rect(Rect2(roundf(p.x), roundf(p.y), 1, 1), Color(r.col, a))
	for p in _parts:
		draw_rect(Rect2(roundf(p.p.x), roundf(p.p.y), p.s, p.s), Color(p.col, clampf(p.life * 3.0, 0.0, 1.0)))
	if bars_visible:
		_bar(alien.position, alien_hp, alien_block)
		_bar(enemy.position, enemy_hp, enemy_block)
		_intent()

func _bar(feet: Vector2, hp: Vector2, block: int) -> void:
	var w := 40
	var x := roundf(feet.x - w / 2.0)
	var y := roundf(ground_y - BAR_UP)
	var ramp: Array = BLK if block > 0 else HPC
	draw_rect(Rect2(x - 1, y - 1, w + 2, 6), INK)
	draw_rect(Rect2(x, y, w, 4), Color("3c3a6c"))
	var fw := roundf(w * clampf(hp.x / hp.y, 0.0, 1.0))
	draw_rect(Rect2(x, y, fw, 4), ramp[1])
	draw_rect(Rect2(x, y, fw, 1), ramp[2])
	draw_rect(Rect2(x, y + 3, fw, 1), ramp[0])
	if block > 0:      # little shield tab on the left end
		var s := Rect2(x - 6, y - 2, 6, 8)
		draw_rect(s.grow(1), INK)
		draw_rect(s, BLK[1])
		draw_rect(Rect2(s.position, Vector2(6, 1)), BLK[2])

func _intent() -> void:
	if intent == "" or not enemy.visible:
		return
	var c := Vector2(roundf(enemy.position.x), roundf(ground_y - INTENT_UP + sin(_clock * 3.0) * 1.5))
	var ramp: Array = BLK if intent == "block" else HPC
	if intent == "block":
		var r := Rect2(c.x - 4, c.y - 5, 9, 9)
		draw_rect(r.grow(1), INK)
		draw_rect(r, ramp[1])
		draw_rect(Rect2(r.position, Vector2(9, 2)), ramp[2])
		draw_rect(Rect2(c.x, c.y - 3, 1, 6), ramp[2])
	else:
		# a fang: downward triangle, one or two of them
		var n := 2 if intent == "multi" else 1
		for k in n:
			var ox := (k - (n - 1) / 2.0) * 7.0
			for row in 9:
				var hw := 4 - row / 2
				if hw < 0:
					break
				draw_rect(Rect2(c.x + ox - hw - 1, c.y - 5 + row, hw * 2 + 3, 1), INK)
				draw_rect(Rect2(c.x + ox - hw, c.y - 5 + row, hw * 2 + 1, 1), ramp[2] if row < 2 else ramp[1])
