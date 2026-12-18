extends Control
class_name Card
## One card. The frame and art are 1x pixel art (64x88) scaled up with nearest filtering;
## the text is laid out at the card's on-screen size so it stays sharp at any zoom
## (pixel fonts scaled as images lose rows at fractional scales). The hand sets the targets.

const SIZE := Vector2(64, 88)
const SILK := preload("res://assets/fonts/Silkscreen.woff2")
const INK := Color("1b1733")

var data: Dictionary
var playable := true:
	set(v):
		playable = v
		modulate = Color(1, 1, 1, modulate.a) if v else Color(0.62, 0.6, 0.72, modulate.a)
var selected := false

# layout targets the hand moves us toward (bottom-centre point, zoom, alpha)
var target_pos := Vector2.ZERO
var target_scale := 3.0
var target_alpha := 1.0
var snap := false
var zoom := 1.0

var _pix: Control
var _labels: Array = []    # [Label, Rect2 at 1x, font size at 1x, shadow]
var _font_zoom := -1.0

func setup(d: Dictionary) -> void:
	data = d
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pix = Control.new()
	_pix.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_pix.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_pix)
	var frame := TextureRect.new()
	frame.texture = load("res://assets/fight/card_frame_%s.png" % d.type)
	_pix.add_child(frame)
	var art := TextureRect.new()
	art.texture = load("res://assets/fight/card_art_%s.png" % d.art)
	art.position = Vector2(5, 17)
	_pix.add_child(art)
	_label(str(d.cost), Rect2(0, 2, 15, 10), INK, false)
	_label(d.name, Rect2(14, 5, 47, 9), Color("f6f2f1"), true)
	_label(d.text.to_upper(), Rect2(6, 54, 52, 28), INK, false, true)
	_set_zoom(1.0)

func _label(txt: String, r: Rect2, col: Color, shadow: bool, wrap := false) -> void:
	var l := Label.new()
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.text = txt
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", SILK)
	l.add_theme_color_override("font_color", col)
	l.add_theme_constant_override("outline_size", 0)
	if shadow:
		l.add_theme_color_override("font_shadow_color", INK)
		l.add_theme_constant_override("shadow_offset_x", 0)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	_labels.append([l, r, shadow])

func _set_zoom(z: float) -> void:
	zoom = z
	size = SIZE * z
	pivot_offset = Vector2(size.x / 2, size.y)
	_pix.scale = Vector2(z, z)
	var fz := roundf(z * 4.0) / 4.0          # re-layout text in quarter steps only
	if fz == _font_zoom:
		return
	_font_zoom = fz
	for e in _labels:
		var l: Label = e[0]
		var r: Rect2 = e[1]
		l.add_theme_font_size_override("font_size", maxi(4, int(roundf(8.0 * fz))))
		if e[2]:
			l.add_theme_constant_override("shadow_offset_y", maxi(1, int(fz)))
		l.position = r.position * z
		l.size = r.size * z
	# keep the text centred while the frame scales between font steps
	for e in _labels:
		e[0].position = e[1].position * z

func _process(delta: float) -> void:
	var k := 1.0 if snap else 1.0 - exp(-delta * 16.0)
	snap = false
	var z: float = lerpf(zoom, target_scale, k)
	if absf(z - target_scale) < 0.01:
		z = target_scale
	if z != zoom or size.x == 0.0:
		_set_zoom(z)
	position = position.lerp(target_pos - pivot_offset, k)
	modulate.a = lerpf(modulate.a, target_alpha, k)

## Rect as drawn, in the hand's coordinates (for hit tests).
func hit_rect() -> Rect2:
	return Rect2(position, size)
