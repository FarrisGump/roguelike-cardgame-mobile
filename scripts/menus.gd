extends CanvasLayer
## Autoload "Menus": shared overlays used by every screen.
## pause_menu(), open_settings(), deck_view(), library(), confirm(), end_screen().

const SETTINGS_SCENE := preload("res://scenes/settings_panel.tscn")

var _stack: Array[Control] = []
var _settings: Control

func _ready() -> void:
	layer = 60
	process_mode = Node.PROCESS_MODE_ALWAYS
	_settings = SETTINGS_SCENE.instantiate()
	add_child(_settings)

func is_open() -> bool:
	return not _stack.is_empty() or _settings.visible

func close_top() -> void:
	if _settings.visible:
		_settings.close()
	elif not _stack.is_empty():
		_pop()

func _push(c: Control) -> Control:
	add_child(c)
	_stack.append(c)
	UIKit.fade_in(c)
	return c

func _pop() -> void:
	var c: Control = _stack.pop_back()
	if c:
		c.queue_free()

func close_all() -> void:
	while not _stack.is_empty():
		_pop()
	if _settings.visible:
		_settings.close()

# Android back button / Escape: close the top overlay, or open pause on the map.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or (event is InputEventKey and event.pressed and event.keycode == KEY_BACK):
		if is_open():
			close_top()
		elif get_tree().current_scene and get_tree().current_scene.has_method("open_pause"):
			get_tree().current_scene.open_pause()
		get_viewport().set_input_as_handled()

# ---------------------------------------------------------------- settings

func open_settings() -> void:
	_settings.open()

# ---------------------------------------------------------------- pause

func pause_menu() -> void:
	var root := UIKit.overlay()
	var v := UIKit.center_panel(root, 560)
	v.add_child(UIKit.title("PAUSED"))
	var c: Dictionary = Chakras.LIST[Run.class_index]
	v.add_child(UIKit.body("%s  ·  floor %d of %d  ·  %s" % [c.class, Run.floor_index + 1, Run.FLOORS, _clock(Run.play_msec)], 24, UIKit.MID))
	var resume := UIKit.button("RESUME", true)
	resume.pressed.connect(_pop)
	v.add_child(resume)
	var deck := UIKit.button("DECK  (%d)" % Run.deck.size())
	deck.pressed.connect(deck_view)
	v.add_child(deck)
	var settings := UIKit.button("SETTINGS")
	settings.pressed.connect(open_settings)
	v.add_child(settings)
	var menu := UIKit.button("SAVE & MAIN MENU")
	menu.pressed.connect(func():
		Run.save()
		close_all()
		Transition.change_scene("res://scenes/main_menu.tscn"))
	v.add_child(menu)
	var abandon := UIKit.button("ABANDON RUN")
	abandon.add_theme_color_override("font_color", UIKit.PINK)
	abandon.pressed.connect(func():
		confirm("Abandon this run? Progress is lost.", "ABANDON", func():
			close_all()
			end_screen(false, "You let go of this ascent.")))
	v.add_child(abandon)
	_push(root)

# ---------------------------------------------------------------- deck / library

func deck_view(title_text := "DECK", cards: Array = [], on_pick: Callable = Callable()) -> void:
	var list: Array = cards if not cards.is_empty() else Run.deck
	var root := UIKit.overlay(0.85)
	var v := UIKit.center_panel(root, 660)
	v.add_child(UIKit.title(title_text, UIKit.SKIN, 40))
	if on_pick.is_null():
		var off := Run.off_class_count()
		v.add_child(UIKit.body("%d cards%s" % [list.size(), ("  ·  %d off-class" % off) if off > 0 else ""], 22, UIKit.MID))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0, minf(640.0, get_viewport().get_visible_rect().size.y - 400.0))
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	scroll.add_child(grid)
	for i in list.size():
		var card: String = str(list[i])
		var b := UIKit.card_button(card)
		b.custom_minimum_size = Vector2(180, 150)
		if on_pick.is_null():
			b.disabled = false
		else:
			var idx := i
			b.pressed.connect(func():
				_pop()
				on_pick.call(idx))
		grid.add_child(b)
	var close := UIKit.button("BACK")
	close.pressed.connect(_pop)
	v.add_child(close)
	_push(root)

func library() -> void:
	var root := UIKit.overlay(0.85)
	var v := UIKit.center_panel(root, 660)
	v.add_child(UIKit.title("CARD LIBRARY", UIKit.SKIN, 40))
	v.add_child(UIKit.body("Each chakra is a class with its own cards. Cards from other classes can be found on a run.", 22, UIKit.MID))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0, minf(700.0, get_viewport().get_visible_rect().size.y - 420.0))
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 14)
	scroll.add_child(col)
	for i in Chakras.LIST.size():
		var c: Dictionary = Chakras.LIST[i]
		col.add_child(UIKit.title("%s  ·  %s" % [c.title.to_upper(), c.class.to_upper()], Chakras.ramp(i, 4), 26))
		col.add_child(UIKit.body("%s: %s" % [c.mechanic, c.desc], 20, UIKit.PALE))
		col.add_child(UIKit.body(", ".join([Cards.SIGNATURE[i]] + Cards.POOL[i]), 20, Chakras.ramp(i, 3)))
	var close := UIKit.button("BACK")
	close.pressed.connect(_pop)
	v.add_child(close)
	_push(root)

# ---------------------------------------------------------------- confirm

func confirm(text: String, yes_text: String, on_yes: Callable) -> void:
	var root := UIKit.overlay()
	var v := UIKit.center_panel(root, 540)
	v.add_child(UIKit.body(text, 30, UIKit.SKIN))
	var r := UIKit.row()
	var no := UIKit.button("CANCEL")
	no.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	no.pressed.connect(_pop)
	var yes := UIKit.button(yes_text, true)
	yes.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	yes.pressed.connect(func():
		_pop()
		on_yes.call())
	r.add_child(no)
	r.add_child(yes)
	v.add_child(r)
	_push(root)

# ---------------------------------------------------------------- end of run

func end_screen(victory: bool, line := "") -> void:
	var root := UIKit.overlay(0.9)
	var v := UIKit.center_panel(root, 600)
	v.add_child(UIKit.title("ASCENDED" if victory else "YOUR LIGHT FADES", UIKit.GOLD if victory else UIKit.PINK, 46))
	if line != "":
		v.add_child(UIKit.body(line, 26, UIKit.PALE))
	var c: Dictionary = Chakras.LIST[Run.class_index]
	var stats := "%s\nFloor reached: %d of %d (%s)\nRooms cleared: %d\nDeck: %d cards  ·  Relics: %d\nGold: %d  ·  Time: %s" % [
		c.class, Run.floor_index + 1, Run.FLOORS, Chakras.LIST[Run.floor_index].title,
		Run.rooms_cleared, Run.deck.size(), Run.relics.size(), Run.gold, _clock(Run.play_msec)]
	v.add_child(UIKit.body(stats, 24, UIKit.MID))
	var again := UIKit.button("NEW JOURNEY", true)
	again.pressed.connect(func():
		Run.end_run()
		close_all()
		Transition.change_scene("res://scenes/main_menu.tscn"))
	v.add_child(again)
	Run.clear_save()
	_push(root)

static func _clock(msec: int) -> String:
	var s := msec / 1000
	return "%d:%02d" % [s / 60, s % 60]
