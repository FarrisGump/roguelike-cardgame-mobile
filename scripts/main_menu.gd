extends Control
## Main flow on one screen, so the alien never leaves the centre:
##   MENU      meditating, random chakra aura; tap the sky to re-roll
##   SELECT    choose which chakra (class) to awaken; swipe, arrows or the pips
##   (Begin Journey plays the third-eye cinematic: push-in, a smoky violet eye opens, dive into the void)
##   AWAKENING charge-up, flash, the alien levitates in meditation with glowing eyes
##   AWAKENED  class confirmed; Begin Ascent starts the run (signal), Back calms him again

var _clock := 0.0   # own clock (not wall time) so animation also works in movie capture

signal ascent_started(chakra_index: int)
signal cards_pressed

enum State { MENU, CINEMATIC, SELECT, AWAKENING, AWAKENED }

const SPRITE_HALF := Vector2(32, 32)
const MEDITATE_FRAMES := 16      # assets/alien_meditate3d_sheet.png, smooth-skin 3D render, breathing loop
const MEDITATE_MS := 140.0
const EYE_SHEET := preload("res://assets/third_eye_void_sheet.png")   # 76 frames of 120x214, 10 per row
const EYE_FRAME := Vector2(120, 214)
const EYE_COLS := 10
const EYE_DELAYS := [160, 160, 140, 120, 90, 90, 90, 90, 90, 90, 90, 90, 90, 90, 90, 90, 90, 90, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 90, 90, 90, 90, 90, 90, 160, 200, 260, 380, 110, 100, 90, 80, 70, 60, 55, 50, 50, 45, 45, 45, 45, 45, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 90, 120, 160, 220, 300, 500, 700]
const WORLD_PX := 6.0   # screen pixels per world pixel (SubViewportContainer.stretch_shrink)

@export var stage_height_ratio := 0.43

@onready var world: SubViewportContainer = $World
@onready var viewport: SubViewport = $World/SubViewport
@onready var sky: ColorRect = $World/SubViewport/Sky
@onready var stage: Node2D = $World/SubViewport/Stage
@onready var back_fx: Node2D = $World/SubViewport/Stage/BackFX
@onready var aura: ColorRect = $World/SubViewport/Stage/Aura
@onready var rings: Node2D = $World/SubViewport/Stage/Rings
@onready var motes: CPUParticles2D = $World/SubViewport/Stage/Motes
@onready var alien: Sprite2D = $World/SubViewport/Stage/Alien
@onready var chakra_point: Node2D = $World/SubViewport/Stage/ChakraPoint
@onready var front_fx: Node2D = $World/SubViewport/Stage/FrontFX

@onready var menu_ui: Control = $UI/Menu
@onready var title_box: Control = $UI/Menu/TitleBox
@onready var menu_chakra: Control = $UI/Menu/ChakraBox
@onready var menu_buttons: Control = $UI/Menu/Buttons
@onready var chakra_name: Label = $UI/Menu/ChakraBox/ChakraName
@onready var chakra_desc: Label = $UI/Menu/ChakraBox/ChakraDesc

@onready var select_ui: Control = $UI/Select
@onready var select_header: Control = $UI/Select/Header
@onready var select_panel: Control = $UI/Select/Panel
@onready var sel_name: Label = %SelName
@onready var sel_sub: Label = %SelSub
@onready var sel_class: Label = %SelClass
@onready var sel_mech: Label = %SelMechanic
@onready var sel_desc: Label = %SelDesc
@onready var pips: HBoxContainer = %Pips
@onready var awaken_btn: Button = %Awaken

@onready var awake_ui: Control = $UI/Awakened
@onready var awake_title: Label = %AwakeTitle
@onready var awake_class: Label = %AwakeClass
@onready var awake_buttons: Control = $UI/Awakened/Buttons

@onready var settings_panel: Control = $UI/SettingsPanel

var state := State.MENU
var chakra_index := -1
var _flash := 0.0
var _awaken := 0.0          # 0 meditating .. 1 power stance (drives frame, fx, eyes)
var _float := 0.0           # levitation in world px
var _shake := 0.0
var _touch_start := Vector2.ZERO
var _home := {}             # resting positions of UI groups
var _portrait := {}         # anchors/offsets from the scene, restored in portrait
var _cine: Control          # third-eye cinematic overlay while it plays
var _cine_rect: TextureRect
var _cine_atlas: AtlasTexture
var _cine_frame := 0
var _cine_t := 0.0
var _cine_done: Callable
var _cine_ending := false

func _ready() -> void:
	randomize()
	viewport.size_changed.connect(_layout)
	world.gui_input.connect(_on_world_input)
	$UI/Menu/Buttons/Begin.pressed.connect(go_to_select)
	$UI/Menu/Buttons/Row/Cards.pressed.connect(func(): Sound.chime(1.0, 0.6); cards_pressed.emit(); Menus.library())
	_add_continue()
	$UI/Menu/Buttons/Row/Settings.pressed.connect(func(): Sound.chime(1.0, 0.6); settings_panel.open())
	%Prev.pressed.connect(func(): _step_select(-1))
	%Next.pressed.connect(func(): _step_select(1))
	%Back.pressed.connect(back_to_menu)
	awaken_btn.pressed.connect(awaken)
	%Ascend.pressed.connect(_ascend)
	%Calm.pressed.connect(calm)
	Settings.changed.connect(_apply_settings)
	_build_pips()
	for n in [title_box, menu_chakra, menu_buttons, select_header, select_panel, awake_ui]:
		_home[n] = n.position
	select_ui.visible = false
	awake_ui.visible = false
	for n in [title_box, menu_chakra, menu_buttons, select_header, select_panel, awake_ui]:
		_portrait[n] = [n.anchor_left, n.anchor_top, n.anchor_right, n.anchor_bottom,
			n.offset_left, n.offset_top, n.offset_right, n.offset_bottom]
	Transition.orientation_changed.connect(func(_l): _apply_orientation())
	_apply_orientation()
	_layout()
	_apply_settings()
	set_chakra(Chakras.random_index(), false)
	_add_version_label()

func _layout() -> void:
	var size := Vector2(viewport.size)
	stage.position = Vector2(round(size.x / 2.0), round(size.y * stage_height_ratio))
	_capture_homes.call_deferred()

func _capture_homes() -> void:
	# resting positions of the UI groups, re-read after the screen size changes
	for n in [title_box, menu_chakra, menu_buttons, select_header, select_panel, awake_ui]:
		var tweening: bool = n.modulate.a > 0.01 and n.modulate.a < 0.99
		if not tweening:
			_home[n] = n.position

## Portrait keeps the scene layout. Landscape moves the menus to the sides of the alien.
func _apply_orientation() -> void:
	var vs := get_viewport_rect().size
	var landscape := vs.x > vs.y
	for n in _portrait:
		var v: Array = _portrait[n]
		_place(n, v)
	if landscape:
		_place(title_box, [0.0, 0.5, 0.34, 0.5, 20, -170, -20, 120])
		_place(menu_buttons, [0.66, 0.5, 1.0, 0.5, 40, -150, -60, 150])
		_place(menu_chakra, [0.25, 0.64, 0.75, 0.64, 0, -10, 0, 90])
		_place(select_header, [0.0, 0.0, 0.34, 0.0, 0, 200, 0, 430])
		_place(select_panel, [0.62, 0.5, 1.0, 0.5, 0, -300, -30, 300])
		_place(awake_ui, [0.64, 0.25, 1.0, 0.85, 20, 0, -60, 0])
	_capture_homes.call_deferred()

func _place(n: Control, v: Array) -> void:
	n.anchor_left = v[0]; n.anchor_top = v[1]; n.anchor_right = v[2]; n.anchor_bottom = v[3]
	n.offset_left = v[4]; n.offset_top = v[5]; n.offset_right = v[6]; n.offset_bottom = v[7]

func _apply_settings() -> void:
	back_fx.reduced_motion = Settings.reduced_motion
	front_fx.reduced_motion = Settings.reduced_motion
	motes.amount = 8 if Settings.reduced_motion else 22

# ---------------------------------------------------------------- per-frame

func _process(delta: float) -> void:
	_clock += delta
	var t := _clock
	# breathing lives in the sheet itself (16-frame loop); quicker when awakened
	alien.position = Vector2(0, round(-_float))
	alien.frame = int(t * 1000.0 / (MEDITATE_MS * lerpf(1.0, 0.6, _awaken))) % MEDITATE_FRAMES
	_cine_step(delta)
	chakra_point.position = Vector2(Chakras.LIST[chakra_index].point) - SPRITE_HALF + alien.position
	chakra_point.visible = _awaken < 0.5
	rings.position.y = rings.ORIGINS.get(rings.style, Vector2(2, -17)).y + alien.position.y
	back_fx.power = _awaken
	front_fx.power = _awaken
	rings.power = _awaken
	alien.material.set_shader_parameter("eye_glow", _awaken)
	sky.material.set_shader_parameter("awaken", _awaken)
	aura.material.set_shader_parameter("intensity", 1.0 + 0.5 * _awaken)
	aura.material.set_shader_parameter("awaken", _awaken)
	if _flash > 0.0:
		_flash = maxf(0.0, _flash - delta * 2.0)
	aura.material.set_shader_parameter("flash", _flash)
	alien.material.set_shader_parameter("flash", clampf(_flash * 1.4 - 0.4, 0.0, 1.0))
	# screen shake in whole world pixels
	if _shake > 0.0:
		_shake = maxf(0.0, _shake - delta * 3.0)
		var amp := int(ceil(_shake * 3.0))
		world.position = Vector2(randi_range(-amp, amp), randi_range(-amp, amp)) * WORLD_PX
	else:
		world.position = Vector2.ZERO

func _kick(strength: float) -> void:
	if Settings.screen_shake and not Settings.reduced_motion:
		_shake = maxf(_shake, strength)

# ---------------------------------------------------------------- chakra

func set_chakra(index: int, animate := true) -> void:
	chakra_index = index
	var c: Dictionary = Chakras.LIST[index]
	var r: Array = c.ramp
	var col: Color = r[2]
	aura.material.set_shader_parameter("aura_color", col)
	alien.material.set_shader_parameter("glow_color", r[4] if index in [4, 6] else r[3])
	_tween_sky(r, animate)
	rings.set_style(c.ring, r)
	back_fx.ramp = r
	front_fx.ramp = r
	chakra_point.color = col
	_style_motes(c.ring, r)
	Sound.set_chakra(index)
	chakra_name.text = c.name
	chakra_name.add_theme_color_override("font_color", r[3] if index != 0 else r[4])
	chakra_desc.text = "%s Chakra  ·  %s" % [c.title, c.element]
	_update_select_text()
	if animate:
		_flash = maxf(_flash, 0.6)
		rings.burst(2)
		for lbl in [chakra_name, chakra_desc]:
			lbl.modulate.a = 0.0
			create_tween().tween_property(lbl, "modulate:a", 1.0, 0.5)

func _tween_sky(r: Array, animate: bool) -> void:
	var targets := {
		"top_color": r[0].darkened(0.35),
		"bottom_color": r[1].darkened(0.15),
		"glow_color": r[2],
		"nebula_color": r[3],
	}
	for key in targets:
		if animate:
			var from: Color = sky.material.get_shader_parameter(key)
			create_tween().tween_method(func(v): sky.material.set_shader_parameter(key, v), from, targets[key], 0.6)
		else:
			sky.material.set_shader_parameter(key, targets[key])

func _style_motes(style: String, r: Array) -> void:
	# each chakra's ambient particles: falling embers, bubbles, sparks, petals...
	var cfg: Dictionary = {
		"root":      {"g": Vector2(0, 6), "v": [2.0, 5.0], "dir": Vector2(0, 1), "spread": 30.0, "pos": Vector2(0, -40), "ext": Vector2(40, 4), "cols": [r[4], r[3]]},
		"sacral":    {"g": Vector2(0, -4), "v": [3.0, 6.0], "dir": Vector2(0, -1), "spread": 20.0, "pos": Vector2(0, 26), "ext": Vector2(30, 4), "cols": [Color("a8fff4"), r[4]]},
		"solar":     {"g": Vector2(0, -10), "v": [8.0, 16.0], "dir": Vector2(0, -1), "spread": 25.0, "pos": Vector2(0, 22), "ext": Vector2(26, 6), "cols": [r[4], r[3]]},
		"heart":     {"g": Vector2(3, 3), "v": [3.0, 7.0], "dir": Vector2(1, 0.3), "spread": 40.0, "pos": Vector2(-30, -30), "ext": Vector2(20, 30), "cols": [r[3], r[4]]},
		"throat":    {"g": Vector2(0, -2), "v": [10.0, 20.0], "dir": Vector2(0, -1), "spread": 180.0, "pos": Vector2(0, -2), "ext": Vector2(6, 6), "cols": [r[3], r[4]]},
		"third_eye": {"g": Vector2(0, 0), "v": [0.5, 2.0], "dir": Vector2(0, -1), "spread": 180.0, "pos": Vector2(0, -10), "ext": Vector2(44, 40), "cols": [Color("7ff4ff"), Color("ff4fd8")]},
		"crown":     {"g": Vector2(0, -5), "v": [2.0, 6.0], "dir": Vector2(0, -1), "spread": 15.0, "pos": Vector2(0, 10), "ext": Vector2(34, 20), "cols": [r[3], r[4]]},
	}[style]
	motes.position = cfg.pos
	motes.gravity = cfg.g
	motes.initial_velocity_min = cfg.v[0]
	motes.initial_velocity_max = cfg.v[1]
	motes.direction = cfg.dir
	motes.spread = cfg.spread
	motes.emission_rect_extents = cfg.ext
	var ramp_g := Gradient.new()
	ramp_g.set_color(0, Color(cfg.cols[0], 0.0))
	ramp_g.add_point(0.15, Color(cfg.cols[0], 1.0))
	ramp_g.add_point(0.7, Color(cfg.cols[1], 0.9))
	ramp_g.set_color(ramp_g.get_point_count() - 1, Color(cfg.cols[1], 0.0))
	motes.color_ramp = ramp_g
	motes.restart()

# ---------------------------------------------------------------- input

func _on_world_input(event: InputEvent) -> void:
	# mouse clicks become touches through the project setting, so touch covers both
	if not (event is InputEventScreenTouch):
		return
	if event.pressed:
		_touch_start = event.position
		return
	var d: Vector2 = event.position - _touch_start
	match state:
		State.MENU:
			if d.length() < 30.0:
				Sound.chime(1.33, 0.8)
				set_chakra(Chakras.random_index(chakra_index))
		State.SELECT:
			if absf(d.x) > 60.0:
				_step_select(-1 if d.x > 0.0 else 1)

# ---------------------------------------------------------------- transitions

func _slide(node: Control, offset: Vector2, show: bool, dur := 0.45, delay := 0.0) -> Tween:
	var home: Vector2 = _home[node]
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC)
	if show:
		node.visible = true
		node.position = home + offset
		node.modulate.a = 0.0
		tw.set_ease(Tween.EASE_OUT)
		tw.tween_property(node, "position", home, dur).set_delay(delay)
		tw.tween_property(node, "modulate:a", 1.0, dur).set_delay(delay)
	else:
		tw.set_ease(Tween.EASE_IN)
		tw.tween_property(node, "position", home + offset, dur).set_delay(delay)
		tw.tween_property(node, "modulate:a", 0.0, dur).set_delay(delay)
	return tw

func go_to_select() -> void:
	if state != State.MENU:
		return
	state = State.CINEMATIC
	Sound.chime(1.0, 1.2)
	_slide(title_box, Vector2(0, -120), false)
	_slide(menu_chakra, Vector2(0, 40), false, 0.35)
	_slide(menu_buttons, Vector2(0, 200), false).finished.connect(func(): menu_ui.visible = false, CONNECT_ONE_SHOT)
	_play_third_eye(_show_select)   # plays even with reduced motion (one-off story beat); tap to skip

func _show_select() -> void:
	state = State.SELECT
	select_ui.visible = true
	_slide(select_header, Vector2(0, -100), true, 0.5, 0.3)
	_slide(select_panel, Vector2(0, 260), true, 0.55, 0.35)
	_update_select_text()

func back_to_menu() -> void:
	if state != State.SELECT:
		return
	state = State.MENU
	Sound.chime(0.75, 0.8)
	_slide(select_header, Vector2(0, -100), false, 0.35)
	_slide(select_panel, Vector2(0, 260), false, 0.4).finished.connect(func(): select_ui.visible = false, CONNECT_ONE_SHOT)
	menu_ui.visible = true
	_slide(title_box, Vector2(0, -120), true, 0.5, 0.25)
	_slide(menu_chakra, Vector2(0, 40), true, 0.5, 0.3)
	_slide(menu_buttons, Vector2(0, 200), true, 0.5, 0.3)

func _step_select(dir: int) -> void:
	if state != State.SELECT:
		return
	Sound.chime([1.0, 1.122, 1.26, 1.335, 1.498, 1.682, 1.888][posmod(chakra_index + dir, 7)], 0.7)
	set_chakra(posmod(chakra_index + dir, Chakras.LIST.size()))
	# little slide of the text in the swipe direction
	var box: Control = %InfoBox
	box.position.x = 40.0 * dir
	create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).tween_property(box, "position:x", 0.0, 0.3)

func _build_pips() -> void:
	for i in Chakras.LIST.size():
		var b := Button.new()
		b.custom_minimum_size = Vector2(56, 56)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(func():
			if state == State.SELECT and i != chakra_index:
				_step_select(i - chakra_index))
		pips.add_child(b)

func _pip_style(col: Color, active: bool) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = col if active else col.darkened(0.45)
	s.border_color = Color("1b1733")
	s.set_border_width_all(4)
	if active:
		s.border_color = Color("ffffff")
		s.set_border_width_all(6)
	s.anti_aliasing = false
	return s

func _update_select_text() -> void:
	if chakra_index < 0 or sel_name == null:
		return
	var c: Dictionary = Chakras.LIST[chakra_index]
	var r: Array = c.ramp
	sel_name.text = c.name
	sel_name.add_theme_color_override("font_color", r[3] if chakra_index != 0 else r[4])
	sel_sub.text = "%s  ·  %s" % [c.title.to_upper(), c.element.to_upper()]
	sel_class.text = c["class"]
	sel_mech.text = "MECHANIC: %s" % c.mechanic.to_upper()
	sel_mech.add_theme_color_override("font_color", r[4])
	sel_desc.text = c.desc
	for i in pips.get_child_count():
		var b: Button = pips.get_child(i)
		var on := i == chakra_index
		for st in ["normal", "hover", "pressed"]:
			b.add_theme_stylebox_override(st, _pip_style(Chakras.color(i), on))
	# Awaken button takes the chakra's colour
	for st in ["normal", "hover", "pressed"]:
		var sb: StyleBoxFlat = awaken_btn.get_theme_stylebox(st).duplicate()
		sb.bg_color = r[2] if st == "normal" else (r[3] if st == "hover" else r[4])
		awaken_btn.add_theme_stylebox_override(st, sb)

# ---------------------------------------------------------------- awakening

func awaken() -> void:
	if state != State.SELECT:
		return
	state = State.AWAKENING
	var c: Dictionary = Chakras.LIST[chakra_index]
	_slide(select_header, Vector2(0, -100), false, 0.35)
	_slide(select_panel, Vector2(0, 260), false, 0.4)
	Sound.chime(0.5, 2.5)
	rings.burst(4)
	var tw := create_tween()
	# 1) charge: aura swells, the alien trembles, rings come faster
	tw.tween_method(_charge, 0.0, 1.0, 0.8)
	# 2) release
	tw.tween_callback(func():
		_flash = 1.0
		_kick(1.0)
		Settings.buzz(120)
		Sound.chime(0.75, 2.0)
		Sound.chime(1.5, 1.6)
		front_fx.shockwave()
		front_fx.spark_burst(60)
		rings.burst(3))
	# 3) rise into the power stance while levitating
	tw.set_parallel()
	tw.tween_property(self, "_awaken", 1.0, 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(self, "_float", 6.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.chain().tween_property(self, "_float", 1.0, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN_OUT)
	tw.chain().tween_callback(func():
		front_fx.shockwave()
		_kick(0.5)
		_show_awakened(c))

func _charge(v: float) -> void:
	_kick(v * 0.25)
	_flash = v * 0.4

func _show_awakened(c: Dictionary) -> void:
	state = State.AWAKENED
	var r: Array = c.ramp
	awake_title.add_theme_color_override("font_color", r[4])
	awake_class.text = "%s  ·  %s" % [c.name, c["class"].to_upper()]
	awake_class.add_theme_color_override("font_color", r[3] if chakra_index != 0 else r[4])
	_slide(awake_ui, Vector2(0, 60), true, 0.5)

func _ascend() -> void:
	if state != State.AWAKENED:
		return
	Sound.chime(1.5, 1.5)
	ascent_started.emit(chakra_index)
	Run.start(chakra_index)
	_flash = 1.0
	_kick(0.6)
	state = State.AWAKENING   # lock input while the smoke rolls in
	Transition.change_scene("res://scenes/map.tscn")

func calm() -> void:
	if state != State.AWAKENED:
		return
	state = State.AWAKENING
	Sound.chime(0.66, 1.5)
	_slide(awake_ui, Vector2(0, 60), false, 0.35)
	var tw := create_tween().set_parallel()
	tw.tween_property(self, "_awaken", 0.0, 0.9).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(self, "_float", 0.0, 0.9).set_trans(Tween.TRANS_SINE)
	tw.chain().tween_callback(func():
		state = State.SELECT
		_slide(select_header, Vector2(0, -100), true, 0.45)
		_slide(select_panel, Vector2(0, 260), true, 0.5, 0.05))


# ---------------------------------------------------------------- third-eye cinematic

## Full-screen overlay: the camera pushes in on the meditating alien, a smoky violet eye opens on his
## forehead and we dive through it into the void, which fades to black. Tap to skip.
func _play_third_eye(done: Callable) -> void:
	_cine_done = done
	_cine_frame = 0
	_cine_t = 0.0
	_cine_ending = false
	_cine = Control.new()
	_cine.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cine.mouse_filter = Control.MOUSE_FILTER_STOP
	var bg := ColorRect.new()
	bg.color = Color("0a0612")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cine.add_child(bg)
	_cine_atlas = AtlasTexture.new()
	_cine_atlas.atlas = EYE_SHEET
	_cine_rect = TextureRect.new()
	_cine_rect.texture = _cine_atlas
	_cine_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cine_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_cine_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_cine_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_cine_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cine.add_child(_cine_rect)
	_cine.gui_input.connect(func(e: InputEvent):
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed and _cine_frame > 3:
			_cine_frame = EYE_DELAYS.size() - 1
			_cine_t = 0.0
			_cine_set_frame())
	add_child(_cine)
	_cine_set_frame()
	_cine.modulate.a = 0.0
	create_tween().tween_property(_cine, "modulate:a", 1.0, 0.35)
	Sound.chime(0.5, 2.0)

func _cine_set_frame() -> void:
	var i := _cine_frame
	_cine_atlas.region = Rect2(Vector2(i % EYE_COLS, i / EYE_COLS) * EYE_FRAME, EYE_FRAME)
	if i == 39:          # the eye fully open, just before the dive
		Sound.chime(0.75, 1.6)
		_kick(0.3)
	if i == 52:          # through into the void
		Sound.chime(0.375, 2.5)

func _cine_step(delta: float) -> void:
	if _cine == null or _cine_ending:
		return
	_cine_t += delta * 1000.0
	while _cine_t >= EYE_DELAYS[_cine_frame]:
		_cine_t -= EYE_DELAYS[_cine_frame]
		if _cine_frame >= EYE_DELAYS.size() - 1:
			_cine_finish()
			return
		_cine_frame += 1
		_cine_set_frame()

func _cine_finish() -> void:
	_cine_ending = true
	_cine_done.call()
	var c := _cine
	_cine = null
	var tw := create_tween()
	tw.tween_property(c, "modulate:a", 0.0, 0.6)
	tw.tween_callback(c.queue_free)

## Build version in the bottom-right corner, so it's obvious which build is running.
func _add_version_label() -> void:
	var l := Label.new()
	l.text = "v" + str(ProjectSettings.get_setting("application/config/version", "?"))
	l.add_theme_font_size_override("font_size", 18)
	l.modulate = Color(1, 1, 1, 0.55)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	l.offset_left = -90; l.offset_top = -34; l.offset_right = -12; l.offset_bottom = -8
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	$UI.add_child(l)

## A saved run shows CONTINUE above Begin Journey.
func _add_continue() -> void:
	if not Run.has_save():
		return
	var box: VBoxContainer = $UI/Menu/Buttons
	var b := UIKit.button("CONTINUE RUN", true, 36)
	box.add_child(b)
	box.move_child(b, 0)
	var begin: Button = $UI/Menu/Buttons/Begin
	begin.theme_type_variation = &""
	begin.add_theme_font_size_override("font_size", 30)
	box.offset_top -= 40
	$UI/Menu/Buttons/Hint.visible = false
	b.pressed.connect(func():
		if state == State.MENU and Run.load_save():
			state = State.AWAKENING
			Transition.change_scene("res://scenes/map.tscn"))
