extends Node2D
## Meditation rings rippling out from the alien's head. Every chakra has its own ring:
##   root      stone squares that expand in heavy heartbeat steps
##   sacral    wavy water ripples, coral inside teal
##   solar     sun-flare rings with flickering rays
##   heart     turning hexagram (two triangles), green and rose
##   throat    dashed 16-segment sound waves fired in chords of three
##   third_eye almond eye-shaped rings with a magenta / cyan prism split
##   crown     thousand-petal lotus rings in shifting rainbow light
## Everything is drawn pixel by pixel so it stays crisp in the low-res world.

var _clock := 0.0   # own clock (not wall time) so animation also works in movie capture

const ORIGINS := {
	"root": Vector2(2, -17), "sacral": Vector2(2, -17), "solar": Vector2(2, -17),
	"heart": Vector2(2, -17), "throat": Vector2(2, -15), "third_eye": Vector2(0, -13),
	"crown": Vector2(1, -26),
}

var style := "heart"
var ramp: Array = [Color("0f4a3c"), Color("18a058"), Color("5ee06a"), Color("ff8fb1"), Color("e8ffd8")]
var power := 0.0          ## 0 meditating .. 1 awakened (faster, bigger, brighter)

var _rings: Array = []    # each: {age, seed}
var _timer := 0.0
var _chord := 0

func set_style(new_style: String, new_ramp: Array) -> void:
	style = new_style
	ramp = new_ramp
	position = ORIGINS.get(style, Vector2(2, -17))
	_rings.clear()
	# start mid-meditation so rings are already rippling
	var age := _lifetime() - _interval() * 0.5
	while age > 0.0:
		_rings.append({"age": age, "seed": randf() * 100.0})
		age -= _interval()

func burst(count: int = 3) -> void:
	for i in count:
		_rings.append({"age": -0.12 * i, "seed": randf() * 100.0})

func _interval() -> float:
	var base: float = {"root": 2.0, "sacral": 1.5, "solar": 1.0, "heart": 1.7,
		"throat": 1.8, "third_eye": 1.6, "crown": 1.3}.get(style, 1.6)
	return base * lerpf(1.0, 0.45, power)

func _lifetime() -> float:
	return {"root": 4.4, "sacral": 4.0, "solar": 3.0, "heart": 4.4,
		"throat": 2.6, "third_eye": 3.6, "crown": 4.0}.get(style, 4.0)

func _process(delta: float) -> void:
	_clock += delta
	_timer += delta
	if style == "throat":
		# chords: three quick rings, then a rest
		var gap := 0.16 if _chord % 3 != 0 else _interval()
		if _timer >= gap:
			_timer = 0.0
			_chord += 1
			_rings.append({"age": 0.0, "seed": randf() * 100.0})
	elif _timer >= _interval():
		_timer -= _interval()
		_rings.append({"age": 0.0, "seed": randf() * 100.0})
	var life := _lifetime()
	for r in _rings:
		r.age += delta
	_rings = _rings.filter(func(r): return r.age < life)
	queue_redraw()

func _draw() -> void:
	var t := _clock
	var life := _lifetime()
	var end_r := lerpf(52.0, 70.0, power)
	for r in _rings:
		if r.age < 0.0:
			continue
		var k: float = r.age / life
		var e := 1.0 - pow(1.0 - k, 2.0)
		if style == "root":
			# heavy, stepped expansion like a heartbeat
			var steps := 7.0
			var s: float = floor(k * steps)
			var f: float = k * steps - s
			e = 1.0 - pow(1.0 - (s + smoothstep(0.0, 0.35, f)) / steps, 1.6)
		var radius := lerpf(15.0, end_r, e)
		var fade := pow(1.0 - k, 1.2)
		var alpha := clampf(fade * (2.0 + power), 0.0, 1.0)
		var dither := fade < 0.3
		match style:
			"root": _draw_root(radius, k, alpha, dither, r.seed, t)
			"sacral": _draw_sacral(radius, k, alpha, dither, t)
			"solar": _draw_solar(radius, k, alpha, dither, r.seed, t)
			"heart": _draw_heart(radius, k, alpha, dither, t)
			"throat": _draw_throat(radius, k, alpha, dither, r.seed)
			"third_eye": _draw_eye(radius, k, alpha, dither)
			"crown": _draw_crown(radius, k, alpha, dither, t)

# ---------- helpers ----------

func _age_color(k: float) -> Color:
	# young rings glow, older rings sink through the ramp
	if k < 0.25:
		return ramp[4].lerp(ramp[3], k / 0.25)
	elif k < 0.6:
		return ramp[3].lerp(ramp[2], (k - 0.25) / 0.35)
	return ramp[2].lerp(ramp[1], (k - 0.6) / 0.4)

## Trace a closed polar curve r(theta) -> pixel set, then plot it.
func _plot_polar(fn: Callable, rmax: float, col: Color, dither: bool, offset := Vector2.ZERO, squash := 1.0, mask := Callable()) -> void:
	var n := int(ceil(TAU * rmax * 1.6)) + 8
	var seen := {}
	for i in n:
		var th := TAU * float(i) / float(n)
		if mask.is_valid() and not mask.call(th):
			continue
		var rr: float = fn.call(th)
		var p := Vector2(round(cos(th) * rr + offset.x), round(sin(th) * rr * squash + offset.y))
		if seen.has(p):
			continue
		seen[p] = true
		if dither and int(p.x + p.y) % 2 != 0:
			continue
		draw_rect(Rect2(p, Vector2.ONE), col)

func _plot_points(pts: Array, col: Color, dither: bool) -> void:
	var seen := {}
	for p in pts:
		var q := Vector2(round(p.x), round(p.y))
		if seen.has(q):
			continue
		seen[q] = true
		if dither and int(q.x + q.y) % 2 != 0:
			continue
		draw_rect(Rect2(q, Vector2.ONE), col)

func _segment(a: Vector2, b: Vector2) -> Array:
	var pts := []
	var n := int(ceil(a.distance_to(b) * 1.5)) + 1
	for i in n + 1:
		pts.append(a.lerp(b, float(i) / n))
	return pts

# ---------- styles ----------

func _draw_root(radius: float, k: float, a: float, dither: bool, seed: float, t: float) -> void:
	var rot := PI / 4.0 + seed * 0.0   # square standing on a corner reads like the root yantra
	var col := Color(_age_color(k), a)
	var fn := func(th: float) -> float:
		var u := th + rot
		var sq := 1.0 / maxf(absf(cos(u)), absf(sin(u)))
		# rocky edge: small stable bumps per ring
		var bump := (sin(th * 9.0 + seed) + sin(th * 23.0 + seed * 2.0)) * 0.6
		return radius * 0.78 * sq + bump
	_plot_polar(fn, radius * 1.15, col, dither, Vector2.ZERO, 0.9)
	# ember inner square trailing behind
	if k < 0.55:
		var inner := func(th: float) -> float:
			var u := th + rot
			return (radius - 4.0) * 0.78 / maxf(absf(cos(u)), absf(sin(u)))
		_plot_polar(inner, radius, Color(ramp[3], a * 0.6), true, Vector2.ZERO, 0.9)

func _draw_sacral(radius: float, k: float, a: float, dither: bool, t: float) -> void:
	var wave := func(th: float) -> float:
		return radius * (1.0 + 0.06 * sin(th * 6.0 + t * 2.4))
	var outer := func(th: float) -> float:
		return radius * (1.0 + 0.06 * sin(th * 6.0 + t * 2.4 + 1.2)) + 3.0
	_plot_polar(wave, radius * 1.1, Color(ramp[3].lerp(ramp[4], 1.0 - k), a), dither, Vector2.ZERO, 0.7)
	_plot_polar(outer, radius * 1.1 + 3.0, Color(Color("3fd0c8").lerp(ramp[1], k), a * 0.85), dither or k > 0.5, Vector2.ZERO, 0.7)

func _draw_solar(radius: float, k: float, a: float, dither: bool, seed: float, t: float) -> void:
	var rot := t * 0.6 + seed
	var flame := func(th: float) -> float:
		var c := maxf(0.0, cos(th * 10.0 + rot))
		var flick := 0.7 + 0.3 * sin(t * 13.0 + th * 10.0 + seed)
		return radius * (1.0 + 0.22 * pow(c, 6.0) * flick)
	_plot_polar(flame, radius * 1.3, Color(_age_color(k * 0.8), a), dither)
	if k < 0.35:
		var core := func(th: float) -> float: return radius - 2.0
		_plot_polar(core, radius, Color(ramp[4], a * 0.8), false)

func _draw_heart(radius: float, k: float, a: float, dither: bool, t: float) -> void:
	var rot := t * 0.25
	var pts_green := []
	var pts_rose := []
	for tri in 2:
		var off := rot + tri * PI / 3.0 - PI / 2.0
		var corners := []
		for i in 3:
			var ang := off + i * TAU / 3.0
			corners.append(Vector2(cos(ang), sin(ang)) * radius)
		for i in 3:
			var seg := _segment(corners[i], corners[(i + 1) % 3])
			if tri == 0: pts_green.append_array(seg)
			else: pts_rose.append_array(seg)
	_plot_points(pts_green, Color(_age_color(k), a), dither)
	_plot_points(pts_rose, Color(ramp[3].lerp(ramp[1], k), a * 0.9), dither)

func _draw_throat(radius: float, k: float, a: float, dither: bool, seed: float) -> void:
	var r2 := radius * 1.15
	var dash := func(th: float) -> bool:
		return fmod(th * 16.0 / TAU + seed, 1.0) < 0.62   # 16 segments, like the 16-petal lotus
	var fn := func(th: float) -> float: return r2
	_plot_polar(fn, r2, Color(_age_color(k), a), dither, Vector2.ZERO, 0.85, dash)

func _draw_eye(radius: float, k: float, a: float, dither: bool) -> void:
	var col := _age_color(k)
	var eye := func(th: float) -> float: return 1.0
	# almond curve, drawn three times for a prism split
	var make := func(dx: float) -> Array:
		var pts := []
		var n := int(radius * 12.0) + 16
		for i in n:
			var th := TAU * i / n
			var x := cos(th) * radius * 1.35
			var y := sin(th) * radius * 0.62 * (1.0 - 0.45 * cos(th) * cos(th))
			pts.append(Vector2(x + dx, y))
		return pts
	var split := 1.0 + k * 2.0
	_plot_points(make.call(-split), Color(Color("ff4fd8"), a * 0.7), true)
	_plot_points(make.call(split), Color(Color("7ff4ff"), a * 0.7), true)
	_plot_points(make.call(0.0), Color(col, a), dither)

func _draw_crown(radius: float, k: float, a: float, dither: bool, t: float) -> void:
	# lotus petals, each segment tinted with one of the seven floor colours, cycling
	var n := int(ceil(TAU * radius * 1.8)) + 8
	var seen := {}
	var petals := 12.0
	for i in n:
		var th := TAU * float(i) / n
		var rr := radius * (1.0 + 0.13 * absf(sin(th * petals / 2.0)))
		var p := Vector2(round(cos(th) * rr), round(sin(th) * rr * 0.8 - k * 6.0))
		if seen.has(p):
			continue
		seen[p] = true
		if dither and int(p.x + p.y) % 2 != 0:
			continue
		var hue_i := int(floor(fposmod(th / TAU * 7.0 + t * 0.5, 7.0)))
		var c: Color = Chakras.color(hue_i).lerp(ramp[4], 0.35 + 0.4 * (1.0 - k))
		draw_rect(Rect2(p, Vector2.ONE), Color(c, a))
