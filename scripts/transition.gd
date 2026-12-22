extends CanvasLayer
## Autoload "Transition": black pixel smoke between screens and when the phone turns.
##   await Transition.cover()      smoke rolls in until the screen is black
##   await Transition.reveal()     smoke clears
##   Transition.change_scene(path) cover, swap scene, reveal
## When the window flips between portrait and landscape, the screen only rotates into
## place, the way the phone turned (read from the accelerometer), and black smoke trails
## off the bottom of the turning screen onto the background behind it, opposite to the
## turn (shaders/rotate_smoke).
## Under reduced motion it falls back to the old clock-hand smoke sweep.

signal orientation_changed(landscape: bool)

var landscape := false
var _rect: ColorRect
var _mat: ShaderMaterial
var _busy := false
var _spin_rect: ColorRect
var _spin_mat: ShaderMaterial
var _spinning := 0      # bumped per flip so a newer flip cancels an older one
## Length of the spin in seconds.
const SPIN_TIME := 1.1
## Extra time (as a share of the turn) for the smoke to clear after the screen settles.
const SMOKE_CLEAR := 0.45
var _land_sign := 1.0     # which way the phone tipped when it last went landscape
## Flip this if the sweep turns the wrong way on a device.
const ACCEL_SIGN := 1.0

func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rect = ColorRect.new()
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# the spinning screen sits under the cover smoke (it reads the screen behind it)
	_spin_rect = ColorRect.new()
	_spin_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_spin_rect.mouse_filter = Control.MOUSE_FILTER_STOP
	_spin_mat = ShaderMaterial.new()
	_spin_mat.shader = load("res://shaders/rotate_smoke.gdshader")
	_spin_rect.material = _spin_mat
	_spin_rect.visible = false
	add_child(_spin_rect)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/smoke_transition.gdshader")
	_rect.material = _mat
	add_child(_rect)
	_set_progress(0.0)
	landscape = _is_landscape()
	get_tree().root.size_changed.connect(_on_resized)

func _is_landscape() -> bool:
	var s := get_viewport().get_visible_rect().size
	return s.x > s.y

func _set_progress(v: float) -> void:
	_mat.set_shader_parameter("progress", v)
	_rect.visible = v > 0.0
	_rect.mouse_filter = Control.MOUSE_FILTER_STOP if v > 0.5 else Control.MOUSE_FILTER_IGNORE

func _tween(to: float, dur: float) -> void:
	var from: float = _mat.get_shader_parameter("progress")
	var tw := create_tween()
	tw.tween_method(_set_progress, from, to, dur).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await tw.finished

## +1 = the phone turned clockwise, -1 = counter-clockwise.
func _turn_dir(now_landscape: bool) -> float:
	var g := Input.get_accelerometer()
	if now_landscape:
		if absf(g.x) > 2.0:
			_land_sign = signf(g.x) * ACCEL_SIGN
		return _land_sign
	return -_land_sign      # turning back to portrait undoes the last turn

func cover(dur := 0.6) -> void:
	await _tween(1.0, dur)

func reveal(dur := 0.8) -> void:
	await _tween(0.0, dur)

func change_scene(path: String) -> void:
	if _busy:
		return
	_busy = true
	await cover()
	get_tree().change_scene_to_file(path)
	await get_tree().process_frame
	await get_tree().process_frame
	await reveal()
	_busy = false

func _on_resized() -> void:
	var now := _is_landscape()
	if now == landscape:
		return
	landscape = now
	orientation_changed.emit(now)
	if _busy:
		return
	var dir := _turn_dir(now)
	if Settings.reduced_motion:
		# snap to smoke, let the new layout settle, then sweep it away in the turn direction
		_mat.set_shader_parameter("mode", 1)
		_mat.set_shader_parameter("dir", dir)
		_set_progress(1.0)
		await get_tree().create_timer(0.12).timeout
		await _tween(0.0, 0.85)
		_mat.set_shader_parameter("mode", 0)
		return
	await _spin(dir)

## The new layout, still turned sideways, rotates into place with a smoke tail.
func _spin(dir: float) -> void:
	_spinning += 1
	var me := _spinning
	_spin_mat.set_shader_parameter("dir", dir)
	_spin_mat.set_shader_parameter("progress", 0.0)
	_spin_rect.visible = true
	await get_tree().process_frame
	await get_tree().process_frame
	if me != _spinning:
		return
	var tw := create_tween()
	tw.tween_method(func(v: float): _spin_mat.set_shader_parameter("progress", v), 0.0, 1.0 + SMOKE_CLEAR, SPIN_TIME * (1.0 + SMOKE_CLEAR))
	await tw.finished
	if me == _spinning:
		_spin_rect.visible = false
