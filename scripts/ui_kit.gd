class_name UIKit
## Small builders so every code-built screen shares the main theme's look.

const THEME := preload("res://assets/main_theme.tres")
const BODY_FONT := preload("res://assets/fonts/PixelifySans.woff2")
const INK := Color("1b1733")
const VOID := Color("0d0c1e")
const PALE := Color("e6e1ec")
const SKIN := Color("f6f2f1")
const MID := Color("9d9ac8")
const MINT := Color("4fd6a8")
const PINK := Color("d9577a")
const GOLD := Color("f2c35b")
const BLUE := Color("5f9ee8")
const VIOLET := Color("b07ae8")

## Full-screen layer: a dim backdrop that eats input, plus a centred column.
static func overlay(dim_alpha := 0.72) -> Control:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.theme = THEME
	root.mouse_filter = Control.MOUSE_FILTER_STOP
	var dim := ColorRect.new()
	dim.name = "Dim"
	dim.color = Color(VOID, dim_alpha)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(dim)
	return root

static func center_panel(root: Control, width := 600.0) -> VBoxContainer:
	var cc := CenterContainer.new()
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(cc)
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(width, 0)
	cc.add_child(panel)
	var margin := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 28)
	panel.add_child(margin)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 18)
	margin.add_child(v)
	return v

static func title(text: String, color := SKIN, size := 44) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 12)
	return l

static func body(text: String, size := 28, color := PALE) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", BODY_FONT)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	return l

static func button(text: String, primary := false, size := 28) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 76)
	if primary:
		b.theme_type_variation = &"PrimaryButton"
	b.add_theme_font_size_override("font_size", size)
	b.pressed.connect(func(): Sound.chime(1.0, 0.5))
	return b

static func row(sep := 16) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	return h

## Card-shaped button for card picks (name + class colour stripe).
static func card_button(card: String, sub := "") -> Button:
	var b := button("", false, 22)
	b.custom_minimum_size = Vector2(150, 200)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var ci := Cards.class_of(card)
	var col: Color = Chakras.color(ci) if ci >= 0 else MID
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	b.add_child(v)
	var stripe := ColorRect.new()
	stripe.color = col
	stripe.custom_minimum_size = Vector2(0, 10)
	stripe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(stripe)
	var name_l := body(card.to_upper(), 22, SKIN)
	name_l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(name_l)
	if sub != "":
		var s := body(sub, 20, GOLD)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(s)
	return b

static func fade_in(n: CanvasItem, t := 0.2) -> void:
	n.modulate.a = 0.0
	n.create_tween().tween_property(n, "modulate:a", 1.0, t)
