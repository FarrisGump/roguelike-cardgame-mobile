extends CanvasLayer
## Autoload "Debug": developer menu.
## Open it with F1 or the ` key, or tap the top-left corner of the screen 5 times quickly.
## Disable for release builds with the project setting application/config/dev_menu = false.

var enabled := true
var show_fps := false
var _taps: Array[int] = []
var _panel: Control
var _fps: Label
var _status: Label
var _speeds := [1.0, 2.0, 4.0, 0.5]
var _speed_i := 0

func _ready() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	enabled = ProjectSettings.get_setting("application/config/dev_menu", true)
	_fps = Label.new()
	_fps.position = Vector2(12, 8)
	_fps.add_theme_font_size_override("font_size", 22)
	_fps.add_theme_color_override("font_color", Color("4fd6a8"))
	_fps.add_theme_color_override("font_outline_color", UIKit.INK)
	_fps.add_theme_constant_override("outline_size", 8)
	_fps.visible = false
	add_child(_fps)

func _process(_d: float) -> void:
	if _fps.visible:
		var flags := []
		if Run.god_mode: flags.append("GOD")
		if Run.free_move: flags.append("FREE")
		if Run.infinite_gold: flags.append("$∞")
		if Engine.time_scale != 1.0: flags.append("x%s" % Engine.time_scale)
		_fps.text = "%d fps  %s" % [Engine.get_frames_per_second(), " ".join(flags)]

func _input(event: InputEvent) -> void:
	if not enabled:
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_F1, KEY_QUOTELEFT]:
		toggle()
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenTouch and event.pressed and event.position.x < 90 and event.position.y < 90:
		var now := Time.get_ticks_msec()
		_taps.append(now)
		while not _taps.is_empty() and now - _taps[0] > 2000:
			_taps.pop_front()
		if _taps.size() >= 5:
			_taps.clear()
			toggle()

func toggle() -> void:
	if _panel and is_instance_valid(_panel):
		_panel.queue_free()
		_panel = null
	else:
		_build()

func _scene_call(method: String) -> void:
	var s := get_tree().current_scene
	if s and s.has_method(method):
		s.call(method)
	else:
		_say("not available on this screen")

func _say(t: String) -> void:
	if _status:
		_status.text = t

func _build() -> void:
	var root := UIKit.overlay(0.55)
	_panel = root
	add_child(root)
	root.get_node("Dim").gui_input.connect(func(e): if e is InputEventScreenTouch and e.pressed: toggle())
	var v := UIKit.center_panel(root, 1240 if get_viewport().get_visible_rect().size.x > get_viewport().get_visible_rect().size.y else 660)
	v.add_child(UIKit.title("DEBUG", UIKit.MINT, 36))
	_status = UIKit.body(_summary(), 20, UIKit.MID)
	v.add_child(_status)
	var grid := GridContainer.new()
	var wide := get_viewport().get_visible_rect().size.x > get_viewport().get_visible_rect().size.y
	grid.columns = 4 if wide else 2
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	v.add_child(grid)
	var add := func(label: String, fn: Callable):
		var b := UIKit.button(label, false, 20)
		b.custom_minimum_size = Vector2(300, 64)
		b.pressed.connect(func():
			fn.call()
			if _status: _status.text = _summary())
		grid.add_child(b)
		return b
	var toggle_btn := func(label: String, getter: Callable, setter: Callable):
		var b: Button = add.call("", func(): pass)
		var refresh := func(): b.text = "%s: %s" % [label, "ON" if getter.call() else "OFF"]
		b.pressed.connect(func():
			setter.call(not getter.call())
			refresh.call())
		refresh.call()
	toggle_btn.call("GOD MODE", func(): return Run.god_mode, func(x): Run.god_mode = x)
	toggle_btn.call("FREE MOVE", func(): return Run.free_move, func(x): Run.free_move = x; Run.changed.emit())
	toggle_btn.call("INFINITE GOLD", func(): return Run.infinite_gold, func(x): Run.infinite_gold = x)
	toggle_btn.call("SHOW FPS", func(): return _fps.visible, func(x): _fps.visible = x)
	add.call("FULL HEAL", func(): Run.heal(Run.max_hp))
	add.call("+10 MAX HP", func(): Run.max_hp += 10; Run.heal(10))
	add.call("+100 GOLD", func(): Run.add_gold(100))
	add.call("-10 HP", func(): Run.damage(10))
	add.call("ADD RANDOM CARD", func(): var ci := randi() % 7; Run.add_card(Cards.POOL[ci][randi() % 6]))
	add.call("ADD RELIC", func(): Run.relics.append(Cards.RELICS[randi() % Cards.RELICS.size()]))
	add.call("WIN CURRENT ROOM", func(): _scene_call("debug_win_room"))
	add.call("JUMP TO BOSS", func(): _scene_call("debug_to_boss"))
	add.call("NEXT FLOOR", func(): _scene_call("debug_next_floor"))
	add.call("REROLL MAP", func(): _scene_call("debug_reroll"))
	add.call("CLASS +1", func(): Run.class_index = (Run.class_index + 1) % 7; Run.changed.emit())
	add.call("OPEN ROOM TYPE", func(): _scene_call("debug_cycle_room"))
	var speed: Button = add.call("SPEED x1", func(): pass)
	speed.pressed.connect(func():
		_speed_i = (_speed_i + 1) % _speeds.size()
		Engine.time_scale = _speeds[_speed_i]
		speed.text = "SPEED x%s" % _speeds[_speed_i])
	add.call("KILL PLAYER", func():
		var g := Run.god_mode
		Run.god_mode = false
		Run.damage(Run.hp)
		Run.god_mode = g)
	add.call("WIN RUN", func(): toggle(); Menus.end_screen(true, "Debug ascent."))
	add.call("DELETE SAVE", func(): Run.clear_save())
	var close := UIKit.button("CLOSE", true)
	close.pressed.connect(toggle)
	v.add_child(close)

func _summary() -> String:
	if Run.map.is_empty():
		return "No run active. Start one to use run controls."
	return "%s  ·  floor %d  ·  HP %d/%d  ·  gold %d  ·  deck %d  ·  relics %d" % [
		Chakras.LIST[Run.class_index].class, Run.floor_index + 1, Run.hp, Run.max_hp, Run.gold, Run.deck.size(), Run.relics.size()]
