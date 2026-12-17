extends Control
## The card hand. Sits over the bottom of the fight scene with no panel behind it (cards float on the ground).
## Landscape: the whole hand is laid out across the bottom; tap a card to lift it, tap again or swipe it up to play.
## Portrait: a carousel. Slide a finger sideways to move through the hand; the centred card grows to full size.
##           Tap the centred card to lift it, tap again or swipe it up to play. Tap a side card to centre it.

signal play_requested(card: Card)
signal selection_changed(card: Card)

var cards: Array[Card] = []
var landscape := false
var focus := 0.0                # portrait carousel position (float while dragging)
var selected: Card = null
var enabled := true
var deal_from := Vector2.ZERO   # where new cards fly in from (draw pile)

const P_SCALE := 4.0            # centred card in portrait
const P_SIDE := 2.5
const L_SCALE := 4.0
const L_LIFT := 4.75

var _press := false
var _start := Vector2.ZERO
var _start_focus := 0.0
var _scrolling := false
var _pressed_card: Card = null
var _hover: Card = null

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

## Height of the strip the hand uses at the bottom of the screen (in UI pixels).
func zone_height() -> float:
	return Card.SIZE.y * (P_SCALE + 0.3) + 60.0 if not landscape else Card.SIZE.y * L_LIFT + 30.0

func add_card(c: Card) -> void:
	add_child(c)
	cards.append(c)
	c._set_zoom(0.6)
	c.position = deal_from - c.pivot_offset
	c.modulate.a = 0.0
	if cards.size() == 1:
		focus = 0.0
	_layout()

func remove_card(c: Card) -> void:
	var i := cards.find(c)
	if i < 0:
		return
	cards.remove_at(i)
	if selected == c:
		selected = null
	if i < focus or focus > cards.size() - 1:
		focus = maxf(0.0, focus - 1.0)
	focus = clampf(roundf(focus), 0.0, maxf(0.0, cards.size() - 1))
	_layout()

func set_landscape(v: bool) -> void:
	landscape = v
	_layout(true)

func deselect() -> void:
	if selected:
		selected.selected = false
		selected = null
		selection_changed.emit(null)
	_layout()

func _select(c: Card) -> void:
	if selected and selected != c:
		selected.selected = false
	selected = c
	c.selected = true
	selection_changed.emit(c)
	Sound.chime(1.5, 0.25)
	_layout()

func _process(_d: float) -> void:
	_layout()

func _layout(snap := false) -> void:
	var W := size.x
	var H := size.y
	var n := cards.size()
	if n == 0:
		return
	if landscape:
		var spacing := minf(Card.SIZE.x * L_SCALE + 10.0, (W - 640.0) / maxf(1.0, n - 1))
		var mid := (n - 1) / 2.0
		for i in n:
			var c := cards[i]
			var off := i - mid
			var lift := c == selected or (c == _hover and not _press)
			c.target_pos = Vector2(W / 2 + off * spacing, H - 14 + off * off * 2.5 - (56.0 if lift else 0.0))
			c.target_scale = L_LIFT if lift else L_SCALE
			c.target_alpha = 1.0
			c.z_index = 50 if lift else i
			c.snap = snap
	else:
		var cx := W / 2
		for i in n:
			var c := cards[i]
			var d := i - focus
			var ad := absf(d)
			var near := minf(ad, 1.0)
			var far := maxf(ad - 1.0, 0.0)
			var sgn := signf(d)
			var s := lerpf(P_SCALE, P_SIDE, near)
			var y := H - 20 + near * 34.0
			if c == selected:
				y -= 48.0
				s += 0.25
			c.target_pos = Vector2(cx + sgn * (near * 190.0 + far * 92.0), y)
			c.target_scale = s
			c.target_alpha = 1.0 if ad < 2.6 else 0.0
			c.z_index = 100 - int(ad * 10.0)
			c.snap = snap

func card_at(p: Vector2) -> Card:
	var best: Card = null
	for c in cards:
		if c.modulate.a > 0.3 and c.hit_rect().has_point(p - global_position):
			if best == null or c.z_index > best.z_index:
				best = c
	return best

func in_zone(p: Vector2) -> bool:
	return p.y > global_position.y + size.y - zone_height()

func _input(event: InputEvent) -> void:
	if not enabled or not is_visible_in_tree():
		return
	if event is InputEventMouseMotion and landscape and not _press:
		var h := card_at(event.position)
		if h != _hover:
			_hover = h
	if event is InputEventScreenTouch:
		if event.pressed:
			if not in_zone(event.position) and card_at(event.position) == null:
				return
			_press = true
			_start = event.position
			_start_focus = focus
			_scrolling = false
			_pressed_card = card_at(event.position)
			get_viewport().set_input_as_handled()
		elif _press:
			_press = false
			get_viewport().set_input_as_handled()
			_release(event.position)
	elif event is InputEventScreenDrag and _press:
		var dx: float = event.position.x - _start.x
		var dy: float = event.position.y - _start.y
		if not landscape and not _scrolling and absf(dx) > 14.0 and absf(dx) > absf(dy):
			_scrolling = true
			if selected:
				deselect()
		if _scrolling:
			focus = clampf(_start_focus - dx / 190.0, -0.35, cards.size() - 0.65)
		get_viewport().set_input_as_handled()

func _release(p: Vector2) -> void:
	var dy := p.y - _start.y
	if _scrolling:
		_scrolling = false
		var target := clampf(roundf(focus), 0.0, maxf(0.0, cards.size() - 1))
		var tw := create_tween()
		tw.tween_property(self, "focus", target, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		Sound.chime(1.2, 0.15)
		return
	var c := _pressed_card
	if c == null:
		deselect()
		return
	var centred := landscape or cards.find(c) == int(roundf(focus))
	if dy < -90.0 and centred:          # swiped up: play
		play_requested.emit(c)
		return
	if not centred:                     # portrait: tap a side card to bring it to the middle
		var tw := create_tween()
		tw.tween_property(self, "focus", float(cards.find(c)), 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		Sound.chime(1.2, 0.15)
		return
	if c == selected:
		play_requested.emit(c)
	else:
		_select(c)
