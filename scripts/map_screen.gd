extends Control
## Floor map screen. Tap a glowing room to walk there; arriving opens that room's screen
## (scripts/room_screen.gd). Beating the boss climbs to the next chakra floor; beating the
## crown boss ends the run. Top bar: HP, gold, floor, deck and pause.

const ROOM_INFO := {
	"fight": ["FIGHT", "A battle against the floor's creatures."],
	"elite": ["ELITE", "A tougher foe. Better rewards, a relic chance."],
	"event": ["UNKNOWN", "Something strange waits here. A choice, a gift or a trap."],
	"shop": ["MERCHANT", "Trade gold for cards, relics and card removal."],
	"rest": ["REST", "Meditate to heal, or focus to upgrade a card."],
	"treasure": ["TREASURE", "A chest. A relic waits inside."],
}

@onready var viewport: SubViewport = $World/SubViewport
@onready var map_view: Node2D = $World/SubViewport/MapView
@onready var sky: ColorRect = $World/SubViewport/Sky
@onready var hp_label: Label = %HP
@onready var gold_label: Label = %Gold
@onready var floor_label: Label = %FloorNum
@onready var floor_name: Label = %FloorName
@onready var boss_label: Label = %BossName
@onready var hint: Label = %Hint
@onready var room_panel: Control = $UI/RoomPanel
@onready var fade: ColorRect = $UI/Fade

var _pending := -1
var _room: Control

func _ready() -> void:
	if Run.map.is_empty():
		Run.start(randi() % 7)   # opened directly in the editor: start a test run
	if Run.in_fight:
		# the run was saved mid-fight: go straight back into it
		Transition.change_scene.call_deferred("res://scenes/fight.tscn")
	$World.gui_input.connect(_on_world_input)
	map_view.room_tapped.connect(_on_room_tapped)
	map_view.arrived.connect(_on_arrived)
	%RoomContinue.pressed.connect(_on_room_continue)
	room_panel.visible = false
	Run.changed.connect(_update_bar)
	Run.died.connect(_on_died)
	_add_bar_buttons()
	_apply_floor()
	fade.color = Color(1, 1, 1, 0)
	_banner()

func _apply_floor() -> void:
	var c: Dictionary = Chakras.LIST[Run.floor_index]
	var r: Array = c.ramp
	sky.material.set_shader_parameter("top_color", r[0].darkened(0.35))
	sky.material.set_shader_parameter("bottom_color", r[1].darkened(0.1))
	sky.material.set_shader_parameter("glow_color", r[2])
	sky.material.set_shader_parameter("nebula_color", r[3])
	sky.material.set_shader_parameter("glow_center", Vector2(0.5, 0.2))
	sky.material.set_shader_parameter("glow_strength", 0.35)
	Sound.set_chakra(Run.floor_index)
	floor_label.text = "FLOOR %d/%d" % [Run.floor_index + 1, Run.FLOORS]
	floor_name.text = "%s  ·  %s" % [c.name, c.floor]
	floor_name.add_theme_color_override("font_color", r[4] if Run.floor_index in [0, 4, 6] else r[3])
	boss_label.text = c.boss.to_upper()
	_update_bar()
	map_view._on_resize()

func _update_bar() -> void:
	hp_label.text = "HP %d/%d" % [Run.hp, Run.max_hp]
	gold_label.text = "GOLD %d" % Run.gold if not Run.infinite_gold else "GOLD ∞"
	if Run.free_move:
		hint.text = "free move: any room"
	elif hint.text == "" or hint.text.begins_with("free move"):
		hint.text = "choose your path"
	map_view.queue_redraw()

func _add_bar_buttons() -> void:
	var bar: Control = $UI/TopBar
	bar.mouse_filter = Control.MOUSE_FILTER_PASS
	var row: HBoxContainer = $UI/TopBar/Row
	for spec in [["DECK", func(): Menus.deck_view()], ["II", open_pause]]:
		var b := Button.new()
		b.text = spec[0]
		b.add_theme_font_size_override("font_size", 22)
		b.custom_minimum_size = Vector2(84 if spec[0] == "DECK" else 60, 56)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(func(): Sound.chime(1.0, 0.5))
		b.pressed.connect(spec[1])
		row.add_child(b)

func open_pause() -> void:
	if not Menus.is_open():
		Menus.pause_menu()

func _on_died() -> void:
	if _room and is_instance_valid(_room):
		_room.queue_free()
	Menus.end_screen(false, "Your body gave out on the %s floor." % Chakras.LIST[Run.floor_index].title.to_lower())

func _banner() -> void:
	floor_name.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_interval(0.3)
	tw.tween_property(floor_name, "modulate:a", 1.0, 0.6)

func _on_world_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed and not room_panel.visible and _room == null and not Menus.is_open():
		var shrink: float = $World.stretch_shrink
		map_view.tap(event.position / shrink)

func _on_room_tapped(id: int, reachable: bool) -> void:
	var n: Dictionary = Run.map.nodes[id]
	var title: String = Chakras.LIST[Run.floor_index].boss.to_upper() if n.type == "boss" else ROOM_INFO[n.type][0]
	if reachable:
		Sound.chime(1.26, 0.6)
		map_view.walk_to(id)
	else:
		Sound.chime(0.84, 0.4)
		hint.text = "%s  ·  not on your path" % title if Run.visited.has(id) == false else "%s  ·  cleared" % title

func _on_arrived(id: int) -> void:
	_pending = id
	var n: Dictionary = Run.map.nodes[id]
	if n.type == "fight":
		# the real card battle (scenes/fight.tscn); it returns to the map when done
		Settings.buzz(30)
		Run.save()
		Transition.change_scene("res://scenes/fight.tscn")
		return
	Settings.buzz(30)
	_open_room(n.type)

func _open_room(room_type: String) -> void:
	_room = RoomScreen.make(room_type)
	$UI.add_child(_room)
	_room.done.connect(_on_room_done)

func _on_room_done() -> void:
	_room = null
	_update_bar()
	if _pending >= 0 and Run.is_boss(_pending):
		_pending = -1
		_climb()
	_pending = -1

func _on_room_continue() -> void:
	Sound.chime(1.0, 0.8)
	var tw := create_tween()
	tw.tween_property(room_panel, "modulate:a", 0.0, 0.2)
	tw.tween_callback(func(): room_panel.visible = false)
	if _pending >= 0 and Run.is_boss(_pending):
		tw.tween_callback(_climb)
	_pending = -1

func _climb() -> void:
	Sound.chime(1.5, 2.0)
	if Run.floor_index >= Run.FLOORS - 1:
		Menus.end_screen(true, "You crossed the crown. The alien is whole.")
		return
	await Transition.cover()
	Run.next_floor()
	_apply_floor()
	_banner()
	await get_tree().process_frame
	await Transition.reveal()


# ---------------------------------------------------------------- debug hooks (Debug autoload)

func debug_win_room() -> void:
	if _room and is_instance_valid(_room):
		_room.queue_free()
		_room = null
		Run.rooms_cleared += 1
		_on_room_done()

func debug_to_boss() -> void:
	if _room != null:
		return
	var b: int = Run.map.boss
	for n in Run.map.nodes:
		if n.row == Run.ROWS - 1:
			Run.current = n.id
			break
	map_view.walk_to(b)

func debug_next_floor() -> void:
	if _room and is_instance_valid(_room):
		_room.queue_free()
		_room = null
	_climb()

func debug_reroll() -> void:
	Run.seed_value = randi()
	Run.map = MapGen.generate(Run.seed_value + Run.floor_index * 7919, Run.floor_index)
	Run.current = -1
	Run.visited.clear()
	Run.changed.emit()
	map_view._on_resize()

var _debug_room_i := 0
func debug_cycle_room() -> void:
	if _room != null:
		return
	var types := ["fight", "elite", "event", "shop", "rest", "treasure", "boss"]
	_open_room(types[_debug_room_i % types.size()])
	_debug_room_i += 1
