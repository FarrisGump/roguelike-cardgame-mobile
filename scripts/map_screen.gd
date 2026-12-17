extends Control
## Floor map screen. Tap a glowing room to walk there. Rooms are placeholders for now:
## each opens a card saying what it will be, and Continue clears it.
## Beating the boss climbs to the next chakra floor; beating the crown boss ends the run.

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

func _ready() -> void:
	if Run.map.is_empty():
		Run.start(randi() % 7)   # opened directly in the editor: start a test run
	$World.gui_input.connect(_on_world_input)
	map_view.room_tapped.connect(_on_room_tapped)
	map_view.arrived.connect(_on_arrived)
	%RoomContinue.pressed.connect(_on_room_continue)
	room_panel.visible = false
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
	gold_label.text = "GOLD %d" % Run.gold
	hint.text = "choose your path"

func _banner() -> void:
	floor_name.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_interval(0.3)
	tw.tween_property(floor_name, "modulate:a", 1.0, 0.6)

func _on_world_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed and not room_panel.visible:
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
		Settings.buzz(30)
		Transition.change_scene("res://scenes/fight.tscn")
		return
	var c: Dictionary = Chakras.LIST[Run.floor_index]
	if n.type == "boss":
		%RoomTitle.text = c.boss.to_upper()
		%RoomDesc.text = "The demon of %s guards the way up. Defeat it to climb to the next chakra." % c.title.to_lower()
		%RoomContinue.text = "DEFEAT BOSS" if Run.floor_index < Run.FLOORS - 1 else "FINAL BATTLE"
	else:
		%RoomTitle.text = ROOM_INFO[n.type][0]
		%RoomDesc.text = ROOM_INFO[n.type][1]
		%RoomContinue.text = "CONTINUE"
	%RoomTitle.add_theme_color_override("font_color", map_view.PLATE.get(n.type, c.ramp[3]))
	%RoomNote.text = "room screen coming soon"
	room_panel.visible = true
	room_panel.modulate.a = 0.0
	create_tween().tween_property(room_panel, "modulate:a", 1.0, 0.25)
	Settings.buzz(30)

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
		Run.map = {}
		Transition.change_scene("res://scenes/main_menu.tscn")
		return
	await Transition.cover()
	Run.next_floor()
	_apply_floor()
	_banner()
	await get_tree().process_frame
	await Transition.reveal()
