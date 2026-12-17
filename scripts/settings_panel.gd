extends Control
## Settings overlay. Reads from and writes to the Settings autoload; changes save immediately.

signal closed

@onready var music: HSlider = %MusicSlider
@onready var sfx: HSlider = %SfxSlider
@onready var music_val: Label = %MusicValue
@onready var sfx_val: Label = %SfxValue
@onready var shake: CheckButton = %ShakeToggle
@onready var vibrate: CheckButton = %VibrateToggle
@onready var motion: CheckButton = %MotionToggle
@onready var panel: Control = $Panel

func _ready() -> void:
	visible = false
	music.value_changed.connect(func(v): Settings.set_value("music_volume", v / 100.0); _refresh_labels())
	sfx.value_changed.connect(_on_sfx)
	shake.toggled.connect(func(on): Settings.set_value("screen_shake", on); Sound.chime(1.2, 0.5))
	vibrate.toggled.connect(func(on): Settings.set_value("vibration", on); if on: Settings.buzz(40))
	motion.toggled.connect(func(on): Settings.set_value("reduced_motion", on); Sound.chime(1.2, 0.5))
	%Close.pressed.connect(close)
	$Dim.gui_input.connect(func(e): if e is InputEventScreenTouch and e.pressed: close())

func _on_sfx(v: float) -> void:
	Settings.set_value("sfx_volume", v / 100.0)
	_refresh_labels()
	Sound.chime(1.0, 0.4)

func _refresh_labels() -> void:
	music_val.text = "%d" % int(music.value)
	sfx_val.text = "%d" % int(sfx.value)

func open() -> void:
	music.set_value_no_signal(Settings.music_volume * 100.0)
	sfx.set_value_no_signal(Settings.sfx_volume * 100.0)
	shake.set_pressed_no_signal(Settings.screen_shake)
	vibrate.set_pressed_no_signal(Settings.vibration)
	motion.set_pressed_no_signal(Settings.reduced_motion)
	_refresh_labels()
	visible = true
	modulate.a = 0.0
	panel.position.y += 40.0
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "modulate:a", 1.0, 0.25)
	tw.tween_property(panel, "position:y", panel.position.y - 40.0, 0.3)

func close() -> void:
	Sound.chime(0.75, 0.6)
	var tw := create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_property(self, "modulate:a", 0.0, 0.2)
	tw.tween_callback(func(): visible = false; closed.emit())
