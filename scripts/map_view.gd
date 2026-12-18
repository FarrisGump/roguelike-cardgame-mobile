extends Node2D
## Draws the floor map in the low-res world: paths, room plates with pixel icons, the boss yantra,
## the floor spine on the left and the alien marker. All crisp 1px drawing.

signal room_tapped(id: int, reachable: bool)
signal arrived(id: int)

const INK := Color("1b1733")
const ICONS := {   # 7x7: x = ink, w = shine, a = type light, d = type dark
	"fight": [".....xw", "....xwx", "...xwx.", "x.xwx..", ".xxx...", ".xx....", "x..x..."],
	"elite": ["x.....x", "xx...xx", ".xxxxx.", ".x.x.x.", ".xxxxx.", "..x.x..", "..xxx.."],
	"event": ["..xxx..", ".xx.xx.", "....xx.", "...xx..", "...x...", ".......", "...x..."],
	"shop": ["..xxx..", ".xwaax.", "xxxxxxx", ".xaaax.", "..xax..", "...x...", "......."],
	"rest": ["a.xxx.a", "..xwx..", "xxxwdxx", "xwwwwdx", "xxxwdxx", "..xdx..", "a.xxx.a"],
	"treasure": ["..xxx..", ".xwwwx.", "xdddddx", "...w...", "axxaxxa", "xxx.xxx", "axxxxxa"],
}
# Break-out icons: drawn bigger than the plate and allowed past its rim.
# o = top-left offset from the plate centre. g = type base colour.
const BIG_ICONS := {
	"rest": {"o": Vector2(-7, -7), "ink": "A", "pal": {"A": Color("1b1733"), "B": Color("ffffff"), "C": Color("b8ffe0"), "D": Color("4fd6a8"), "E": Color("1f6b5c"), "F": Color("c8c4e0"), "G": Color("9d9ac8"), "H": Color("4a477a")},
		"rows": ["...AA.AAA......", "..ABBACDDAA....", ".AABDAAEEDDA...", "ABBCCBBAEEEAA..", "ABDCCDDAEEAFGA.", ".AABDAAEEAFHHA.", "ACABDAEEAFHHHGA", "ADEAAEEAFHHHHHA", "ADEEEEAAAAAAAAA", ".ADEEABFFFFFFFA", ".ADEAFAFHGGHHHA", "..AAFHHAAFHAAA.", "...AGHHABHHFA..", "....AAGHAAAA...", "......AAA......"]},
	"treasure": {"o": Vector2(-5, -4), "ink": "A", "pal": {"A": Color("1b1733"), "B": Color("ffffff"), "C": Color("c8864f"), "D": Color("8a522c"), "E": Color("4e2c1c"), "F": Color("fff0b8"), "G": Color("f2c35b"), "H": Color("ffd9a8"), "I": Color("7a4f1f")},
		"rows": [".AAAAAAAAA.", "ABACCCCCABA", "AADDDDDDDAA", "ACEEEEEEEEA", ".AAAFBGAAA.", "AHCCGAICCCA", "AADDFIIDDAA", "ABAEEEEEABA", ".AAAAAAAAA."]},
	"fight": {"o": Vector2(-6, -7), "ink": "A", "pal": {"A": Color("1b1733"), "B": Color("c8c4e0"), "C": Color("ffffff"), "D": Color("ffb3c1"), "E": Color("d9577a"), "F": Color("9d9ac8"), "G": Color("6b2042")},
		"rows": ["...........AA.", ".....AAA..ABCA", "...AADEEAABCFA", "..ADEGGGABCFA.", ".ADGGGGABCFA..", ".AEGAGABCFAA..", "ADGADABCFAGEA.", "AEGADDAFAGGGA.", "AEGGAEDAGGGGA.", ".AAAGADDAGGA..", ".ADDGAAAGGGA..", ".ADDAGGGGGA...", "..AAAEGGAA....", ".....AAA......"]},
	"event": {"o": Vector2(-7, -7), "ink": "A", "pal": {"A": Color("1b1733"), "B": Color("bfe0ff"), "C": Color("5f9ee8"), "D": Color("ffffff"), "E": Color("24447a")},
		"rows": ["......AAA......", "....AABCCAA....", "...ABAAAACCA...", "..ABADDDDAECA..", ".ABADBAADDAECA.", ".ACEAAEADBAEEA.", "ABEEEEADBAEEECA", "ACEEEADBAEEEEEA", "ACEEEADBAEEEEEA", ".ACEEEAAEEEEEA.", ".ACEEADDAEEEEA.", "..ACEADBAEEEA..", "...ACEAAEEEA...", "....AACEEAA....", "......AAA......"]},
	"elite": {"o": Vector2(-6, -6), "ink": "A", "pal": {"A": Color("1b1733"), "B": Color("f2ead8"), "C": Color("b09c86"), "D": Color("ff6ac8"), "E": Color("ffffff")},
		"rows": ["A...........A", "ABA.......ABA", ".ABA.....ABA.", ".ABBAAAAABBA.", "..ABBBBBBBA..", ".ABBBBBBBBBA.", ".ABAAABAAACA.", ".ABADABADACA.", ".ABBBBBBBBCA.", "..ABBCBCBCA..", "..AEAEAEAEA..", "...AAAAAAA..."]},
	"shop": {"o": Vector2(-7, -9), "rows": [".......xxx...", "......xgadx..", "......xxxxx..", "......xgdxxx.", "......xxxawgx", "......xgxxxxx", "....xxxxxagdx", "...xawgxxxxxx", "...xxxxxxagdx", ".xxxagdxxxxxx", "xawxxxxxxagdx", "xxxxagdx.xxx.", "xagdxxx......", ".xxx........."]},
}
# Plates behind break-out icons are darker so the icon pops.
const PLATE_FILL := {"shop": Color("b86e2a"), "fight": Color("9c385b"), "elite": Color("8056ab"), "event": Color("3e6cab"), "rest": Color("349b7e"), "treasure": Color("f2c35b")}
const PLATE_LIGHT := {
	"fight": Color("ffb3c1"), "elite": Color("e8ccff"), "event": Color("bfe0ff"),
	"shop": Color("fff0b8"), "rest": Color("b8ffe0"), "treasure": Color("fff0b8"),
}
const PLATE_DARK := {
	"fight": Color("6b2042"), "elite": Color("5a3a7a"), "event": Color("24447a"),
	"shop": Color("7a4f1f"), "rest": Color("1f6b5c"), "treasure": Color("7a4f1f"),
}
const PLATE := {
	"fight": Color("d9577a"), "elite": Color("b07ae8"), "event": Color("5f9ee8"),
	"shop": Color("f2c35b"), "rest": Color("4fd6a8"), "treasure": Color("f2c35b"),
}
const HEAD := [
	"...OOOOO...", "..OLLLLLO..", ".OLLWWLLMO.", "OLLLLLLLLMO", "OLLLLLLLLMO",
	"OKKLLLLKKMO", "OKKKLLKKKSO", ".OKKLLKKSO.", "..OLLLLSO..", "...OOOO....",
]
const HEAD_COLS := {"O": Color("1b1733"), "L": Color("f6f2f1"), "W": Color("ffffff"),
	"M": Color("c8c4e0"), "S": Color("9d9ac8"), "K": Color("0d0c1e")}

var _clock := 0.0
var marker := Vector2.ZERO       # alien marker position in world px
var moving := false
var _size := Vector2(120, 213)

func _ready() -> void:
	get_viewport().size_changed.connect(_on_resize)
	Run.changed.connect(queue_redraw)
	_on_resize()

func _on_resize() -> void:
	_size = get_viewport_rect().size
	if not moving:
		marker = _marker_home()

func _process(delta: float) -> void:
	_clock += delta
	queue_redraw()

# ---------------------------------------------------------------- layout

func node_pos(n: Dictionary) -> Vector2:
	var rows: int = Run.map.rows
	var top := 66.0
	var bottom := _size.y - 46.0
	if n.type == "boss":
		return Vector2(round(_size.x / 2.0), 44.0)
	var y := lerpf(bottom, top, float(n.row) / float(rows - 1))
	var span := minf(22.0, (_size.x - 36.0) / 4.0)
	var x: float = _size.x / 2.0 + (n.col - 2) * span
	return (Vector2(x, y) + n.jitter).round()

func start_pos() -> Vector2:
	return Vector2(round(_size.x / 2.0), _size.y - 20.0)

func _marker_home() -> Vector2:
	if Run.map.is_empty():
		return start_pos()
	return start_pos() if Run.current == -1 else node_pos(Run.map.nodes[Run.current])

func room_at(world: Vector2) -> int:
	var best := -1
	var best_d := 11.0
	for n in Run.map.nodes:
		var d := node_pos(n).distance_to(world)
		var r := 14.0 if n.type == "boss" else 9.0
		if d < r and d < best_d:
			best = n.id
			best_d = d
	return best

func tap(world: Vector2) -> void:
	if moving or Run.map.is_empty():
		return
	var id := room_at(world)
	if id >= 0:
		room_tapped.emit(id, id in Run.reachable())

func walk_to(id: int) -> void:
	moving = true
	var from := marker
	var to := node_pos(Run.map.nodes[id])
	var tw := create_tween()
	tw.tween_method(func(k: float):
		marker = from.lerp(to, k) + Vector2(0, -sin(k * PI) * 7.0), 0.0, 1.0, 0.55)\
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(func():
		marker = to
		moving = false
		Run.move_to(id)
		arrived.emit(id))

# ---------------------------------------------------------------- drawing

func _px(p: Vector2, c: Color) -> void:
	draw_rect(Rect2(p.round(), Vector2.ONE), c)

func _draw() -> void:
	if Run.map.is_empty():
		return
	var chakra: Dictionary = Chakras.LIST[Run.floor_index]
	var r: Array = chakra.ramp
	var reach := Run.reachable()
	_draw_spine()
	# paths
	for s in Run.map.nodes.filter(func(n): return n.row == 0):
		var lit := Run.current == -1
		_dotted(start_pos(), node_pos(s), r, lit, Run.visited.has(s.id) and Run.visited[0] == s.id)
	for n in Run.map.nodes:
		for id in n.next:
			var a := node_pos(n)
			var b := node_pos(Run.map.nodes[id])
			var walked := _walked(n.id, id)
			var lit: bool = n.id == Run.current and id in reach
			_dotted(a, b, r, lit, walked)
	# start pad
	var sp := start_pos()
	for i in 20:
		var th := TAU * i / 20.0
		_px(sp + Vector2(cos(th) * 6.0, 4.0 + sin(th) * 2.0), Color(r[4], 0.8))
	# rooms
	for n in Run.map.nodes:
		if n.type == "boss":
			_draw_boss(node_pos(n), Run.floor_index, n.id in reach)
		else:
			_draw_room(n, n.id in reach, Run.visited.has(n.id))
	_draw_marker()

func _walked(a: int, b: int) -> bool:
	var i := Run.visited.find(a)
	return i >= 0 and i + 1 < Run.visited.size() and Run.visited[i + 1] == b

func _dotted(a: Vector2, b: Vector2, r: Array, lit: bool, walked: bool) -> void:
	# stop short of the plates
	var dir := (b - a).normalized()
	a += dir * 7.0
	b -= dir * 7.0
	var n := int(a.distance_to(b))
	for i in n + 1:
		var p := a.lerp(b, float(i) / maxf(1.0, n))
		if walked:
			_px(p, Color.WHITE)
		elif lit:
			# marching dots towards the next room
			if int(i - _clock * 10.0) % 3 == 0:
				_px(p, r[4])
			elif i % 3 == 1:
				_px(p, Color(r[3], 0.6))
		elif i % 3 == 0:
			_px(p, Color("c8c4e0", 0.55))

func _plate(c: Vector2, radius: float, fill: Color, rim: Color) -> void:
	var ri := int(ceil(radius))
	for y in range(-ri, ri + 1):
		for x in range(-ri, ri + 1):
			var d := Vector2(x, y).length()
			if d > radius + 0.5:
				continue
			var col := fill
			if d > radius - 0.5:
				col = INK
			elif d > radius - 1.5:
				col = rim
			elif x + y < -radius * 0.6:
				col = fill.lightened(0.25)   # light from the top left
			elif x + y > radius * 0.7:
				col = fill.darkened(0.2)
			_px(c + Vector2(x, y), col)

func _draw_room(n: Dictionary, reachable: bool, visited: bool) -> void:
	var c := node_pos(n)
	var base: Color = PLATE[n.type]
	var radius := 6.0
	if visited and n.id == Run.current:
		return   # the marker stands here
	if visited:
		# cleared rooms shrink to a small ring so the marker and the way ahead stand out
		for i in 24:
			var th := TAU * i / 24.0
			_px(c + Vector2(cos(th), sin(th)) * 3.0, Color("c8c4e0"))
		return
	if reachable:
		radius = 6.0 + (1.0 if fmod(_clock * 2.0, 1.0) < 0.5 else 0.0)
		# glow ring
		var g := Color(Chakras.LIST[Run.floor_index].ramp[4], 0.55)
		for i in 32:
			var th := TAU * i / 32.0 + _clock
			_px(c + Vector2(cos(th), sin(th)) * (radius + 2.5), g)
	var plate_base: Color = PLATE_FILL.get(n.type, base)
	var fill := plate_base
	var ink := INK
	if visited:
		fill = Color("6d6aa4")
		ink = Color("c8c4e0")
	elif not reachable and Run.current != -1 and not _ahead(n.id):
		fill = plate_base.lerp(Color("6d6aa4"), 0.45)   # rooms you can no longer reach: greyed, still readable
		ink = Color("3c3a6c")
	_plate(c, radius, fill, fill.lightened(0.45))
	var dim := fill != plate_base
	var cols := {
		"x": ink,
		"w": Color.WHITE if not dim else fill.lightened(0.35),
		"a": PLATE_LIGHT[n.type] if not dim else fill.lightened(0.25),
		"g": base if not dim else fill.lightened(0.12),
		"d": PLATE_DARK[n.type] if not dim else ink,
	}
	var icon: Array = ICONS[n.type]
	var o := Vector2(-3, -3)
	if BIG_ICONS.has(n.type):
		var big: Dictionary = BIG_ICONS[n.type]
		icon = big.rows
		o = big.o
		if big.has("pal"):
			# explicit-colour icon (round 5+): dim by fading toward the greyed plate
			cols = {}
			for k in big.pal:
				var pc: Color = big.pal[k]
				if k == big.ink:
					cols[k] = ink
				else:
					cols[k] = pc if not dim else pc.lerp(fill, 0.55)
	for y in icon.size():
		for x in icon[y].length():
			var ch: String = icon[y][x]
			if cols.has(ch):
				_px(c + o + Vector2(x, y), cols[ch])

## Rooms that can still be reached from where we stand.
func _ahead(id: int) -> bool:
	if Run.current == -1:
		return true
	var stack: Array = Run.map.nodes[Run.current].next.duplicate()
	var seen := {}
	while not stack.is_empty():
		var k: int = stack.pop_back()
		if k == id:
			return true
		if seen.has(k):
			continue
		seen[k] = true
		stack.append_array(Run.map.nodes[k].next)
	return false

func _draw_boss(c: Vector2, floor_i: int, reachable: bool) -> void:
	var r: Array = Chakras.LIST[floor_i].ramp
	var pulse := 0.5 + 0.5 * sin(_clock * 2.5)
	# halo
	for i in 56:
		var th := TAU * i / 56.0 - _clock * 0.5
		var rr := 15.0 + (1.0 if i % 2 == 0 else 0.0) * pulse
		_px(c + Vector2(cos(th), sin(th)) * rr, Color(r[4], 0.5 + 0.4 * float(reachable)))
	_plate(c, 12.0, r[1], r[3])
	var y: Color = r[4]
	match floor_i:
		0: # root: square
			for i in range(-5, 6):
				for p in [Vector2(i, -5), Vector2(i, 5), Vector2(-5, i), Vector2(5, i)]:
					_px(c + p, y)
		1: # sacral: crescent moon
			for yy in range(-6, 7):
				for xx in range(-6, 7):
					var d1 := Vector2(xx, yy).length()
					var d2 := Vector2(xx + 3, yy - 1).length()
					if d1 <= 6.0 and d2 > 5.0:
						_px(c + Vector2(xx, yy), y)
		2: # solar plexus: downward triangle
			for yy in range(-4, 6):
				var half := int(round((5 - yy) * 0.65))
				for xx in [-half, half]:
					_px(c + Vector2(xx, yy), y)
				if yy == -4:
					for xx in range(-half, half + 1):
						_px(c + Vector2(xx, yy), y)
		3: # heart: hexagram
			for tri in 2:
				var pts := []
				for i in 3:
					var a := -PI / 2.0 + tri * PI / 3.0 + i * TAU / 3.0
					pts.append(c + Vector2(cos(a), sin(a)) * 7.0)
				for i in 3:
					var a2: Vector2 = pts[i]
					var b2: Vector2 = pts[(i + 1) % 3]
					for k in 15:
						_px(a2.lerp(b2, k / 14.0), y if tri == 0 else r[3])
		4: # throat: circle in circle
			for i in 40:
				var th := TAU * i / 40.0
				_px(c + Vector2(cos(th), sin(th)) * 6.0, y)
				_px(c + Vector2(cos(th), sin(th)) * 3.0, r[3])
		5: # third eye: two petals and a point
			for i in 40:
				var th := TAU * i / 40.0
				var p := Vector2(cos(th) * 8.0, sin(th) * 4.0 * (1.0 - 0.45 * cos(th) * cos(th)))
				_px(c + p, y)
			_plate(c, 2.0, Color("0d0c1e"), r[4])
		6: # crown: lotus petals
			for i in 12:
				var th := TAU * i / 12.0 + _clock * 0.3
				for k in range(3, 8):
					_px(c + Vector2(cos(th), sin(th)) * k, y if k < 7 else r[3])
	# the boss's name is shown by the UI layer

func _draw_spine() -> void:
	# seven chakra pips up the left edge: the climb, root at the bottom
	var x := 3.0
	var top := 40.0
	var bottom := _size.y - 20.0
	for i in Run.FLOORS:
		var p := Vector2(x, round(lerpf(bottom, top, float(i) / (Run.FLOORS - 1))))
		var col: Color = Chakras.color(i)
		if i < Run.floor_index:
			col = col.lightened(0.2)
		elif i > Run.floor_index:
			col = col.lerp(Color("6d6aa4"), 0.5)
		if i < Run.FLOORS - 1:
			var q := Vector2(x, round(lerpf(bottom, top, float(i + 1) / (Run.FLOORS - 1))))
			for yy in range(int(q.y) + 3, int(p.y) - 2):
				if yy % 2 == 0:
					_px(Vector2(x, yy), Color("c8c4e0", 0.45))
		var big := i == Run.floor_index
		for o in [Vector2(0, 0), Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
			_px(p + o, col)
		if big:
			for o in [Vector2(2, 0), Vector2(-2, 0), Vector2(0, 2), Vector2(0, -2), Vector2(1, 1), Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1)]:
				_px(p + o, Color(Color.WHITE, 0.6 + 0.4 * sin(_clock * 4.0)))

func _draw_marker() -> void:
	var bob := 0.0 if moving else (-1.0 if fmod(_clock, 1.2) < 0.6 else 0.0)
	var base := marker + Vector2(0, -3 + bob)
	# shadow
	for x in range(-4, 5):
		_px(marker + Vector2(x, 4), Color(INK, 0.55))
	for x in range(-3, 4):
		_px(marker + Vector2(x, 5), Color(INK, 0.35))
	_draw_head_aura(base)
	for y in HEAD.size():
		for x in HEAD[y].length():
			var ch: String = HEAD[y][x]
			if ch != ".":
				_px(base + Vector2(x - 5, y - 5), HEAD_COLS[ch])


# Pulsing class-coloured aura hugging the head silhouette: a solid 1px halo,
# a dithered 2nd ring that breathes, and a few rising sparks.
func _draw_head_aura(base: Vector2) -> void:
	var col: Color = Chakras.color(Run.class_index)
	var pulse := 0.5 + 0.5 * sin(_clock * 3.0)
	var h := HEAD.size()
	var w: int = HEAD[0].length()
	var solid := {}
	for y in h:
		for x in w:
			if HEAD[y][x] != ".":
				solid[Vector2i(x, y)] = true
	var ring1 := {}
	var ring2 := {}
	for k in solid:
		for dy in range(-2, 3):
			for dx in range(-2, 3):
				var q: Vector2i = k + Vector2i(dx, dy)
				if solid.has(q):
					continue
				var d := maxi(absi(dx), absi(dy))
				if d == 1 and absi(dx) + absi(dy) == 1:
					ring1[q] = true
				elif not ring1.has(q):
					ring2[q] = true
	for q in ring1:
		_px(base + Vector2(q.x - 5, q.y - 5), Color(col.lightened(0.25), 0.55 + 0.35 * pulse))
	for q in ring2:
		if ring1.has(q):
			continue
		var checker: bool = (q.x + q.y + int(_clock * 4.0)) % 2 == 0
		if checker:
			_px(base + Vector2(q.x - 5, q.y - 5), Color(col, 0.2 + 0.35 * pulse))
	# rising sparks
	for i in 3:
		var t: float = fmod(_clock * 0.8 + i / 3.0, 1.0)
		var sx := -5.0 + float((i * 5 + 2) % 11)
		var sp := base + Vector2(sx, -7.0 - t * 6.0)
		_px(sp, Color(col.lightened(0.5), 1.0 - t))
