class_name RoomScreen
extends Control
## One room, opened over the map. Combat is a stand-in until the card battle exists:
## FIGHT resolves it with HP loss scaled by room type (god mode skips the damage).
## Shop, rest, event and treasure are fully playable.

signal done   # room resolved, back to the map

const ENEMIES := {
	"fight": ["Dust Imp", "Grave Moth", "Root Crawler", "Ash Wisp", "Hollow Hound"],
	"elite": ["Iron Rakshasa", "Twin-Faced Warden", "The Gilded Maw"],
}
var type := "fight"
var rng: RandomNumberGenerator
var _v: VBoxContainer

static func make(room_type: String) -> Control:
	var s := RoomScreen.new()
	s.type = room_type
	return s

func _ready() -> void:
	rng = Run.rng
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	theme = UIKit.THEME
	mouse_filter = Control.MOUSE_FILTER_STOP
	var dim := ColorRect.new()
	dim.color = Color(UIKit.VOID, 0.78)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	_build()

func _fresh(width := 620.0) -> VBoxContainer:
	for c in get_children():
		if c is CenterContainer:
			c.queue_free()
	_v = UIKit.center_panel(self, width)
	UIKit.fade_in(_v.get_parent().get_parent())
	return _v

func _build() -> void:
	match type:
		"fight", "elite", "boss": _combat()
		"shop": _shop()
		"rest": _rest()
		"event": _event()
		"treasure": _treasure()
		_: _finish()

func _finish() -> void:
	Run.rooms_cleared += 1
	Run.save()
	done.emit()
	queue_free()

func _color() -> Color:
	return {"fight": UIKit.PINK, "elite": UIKit.VIOLET, "boss": Chakras.ramp(Run.floor_index, 4),
		"shop": UIKit.GOLD, "rest": UIKit.MINT, "event": UIKit.BLUE, "treasure": UIKit.GOLD}.get(type, UIKit.SKIN)

# ---------------------------------------------------------------- combat (stand-in)

func _combat() -> void:
	var v := _fresh()
	var foe: String
	if type == "boss":
		foe = Chakras.LIST[Run.floor_index].boss
	else:
		var pool: Array = ENEMIES[type]
		foe = pool[rng.randi() % pool.size()]
	v.add_child(UIKit.title(("BOSS" if type == "boss" else type.to_upper()), _color(), 30))
	v.add_child(UIKit.title(foe.to_upper(), UIKit.SKIN, 44))
	var dmg_range := {"fight": [3, 10], "elite": [8, 18], "boss": [12, 26]}[type] as Array
	var final := type == "boss" and Run.floor_index == Run.FLOORS - 1
	if final:
		dmg_range = [18, 34]
	v.add_child(UIKit.body("Card battles are coming. For now a fight costs %d to %d HP.%s" % [dmg_range[0], dmg_range[1], "  (god mode: no damage)" if Run.god_mode else ""], 24, UIKit.MID))
	var hpl := UIKit.body("HP %d / %d" % [Run.hp, Run.max_hp], 30, UIKit.PINK)
	v.add_child(hpl)
	var fight := UIKit.button("FIGHT", true)
	fight.pressed.connect(func():
		var lost := Run.damage(rng.randi_range(dmg_range[0], dmg_range[1]))
		Settings.buzz(80)
		if Run.hp <= 0:
			queue_free()
			Menus.end_screen(false, "%s was too strong this time." % foe)
			return
		_rewards(lost))
	v.add_child(fight)

func _rewards(lost: int) -> void:
	var v := _fresh()
	var gold := {"fight": rng.randi_range(12, 22), "elite": rng.randi_range(28, 40), "boss": rng.randi_range(60, 90)}[type] as int
	Run.add_gold(gold)
	v.add_child(UIKit.title("VICTORY", UIKit.GOLD))
	v.add_child(UIKit.body("Lost %d HP  ·  +%d gold%s" % [lost, gold, ""], 26, UIKit.PALE))
	if type != "fight" and rng.randf() < (0.5 if type == "elite" else 1.0):
		var relic: String = Cards.RELICS[rng.randi() % Cards.RELICS.size()]
		if not Run.relics.has(relic):
			Run.relics.append(relic)
			v.add_child(UIKit.body("Relic found: %s" % relic, 26, UIKit.VIOLET))
	v.add_child(UIKit.body("Choose a card", 26, UIKit.SKIN))
	var r := UIKit.row(12)
	for card in Cards.reward_choices(Run.class_index, rng):
		var b := UIKit.card_button(card, "off-class" if Cards.class_of(card) != Run.class_index else "")
		var c: String = card
		b.pressed.connect(func():
			Run.add_card(c)
			_finish())
		r.add_child(b)
	v.add_child(r)
	var skip := UIKit.button("SKIP")
	skip.pressed.connect(_finish)
	v.add_child(skip)

# ---------------------------------------------------------------- shop

func _shop() -> void:
	var v := _fresh(660)
	v.add_child(UIKit.title("MERCHANT", UIKit.GOLD))
	var gold_l := UIKit.body("", 28, UIKit.GOLD)
	v.add_child(gold_l)
	var refresh := func(): gold_l.text = "Gold %d%s" % [Run.gold, "  (infinite)" if Run.infinite_gold else ""]
	refresh.call()
	var r := UIKit.row(12)
	for card in Cards.reward_choices(Run.class_index, rng):
		var price := rng.randi_range(45, 80)
		var b := UIKit.card_button(card, "%d g" % price)
		var c: String = card
		b.pressed.connect(func():
			if Run.spend(price):
				Run.add_card(c)
				b.disabled = true
				b.modulate.a = 0.4
				refresh.call()
			else:
				Sound.chime(0.6, 0.5))
		r.add_child(b)
	v.add_child(r)
	var relic: String = Cards.RELICS[rng.randi() % Cards.RELICS.size()]
	var relic_price := rng.randi_range(120, 170)
	var rb := UIKit.button("RELIC: %s  ·  %d g" % [relic.to_upper(), relic_price], false, 22)
	rb.pressed.connect(func():
		if not Run.relics.has(relic) and Run.spend(relic_price):
			Run.relics.append(relic)
			rb.disabled = true
			refresh.call())
	v.add_child(rb)
	var remove := UIKit.button("REMOVE A CARD  ·  75 g", false, 22)
	remove.pressed.connect(func():
		if Run.gold >= 75 or Run.infinite_gold:
			Menus.deck_view("REMOVE WHICH CARD?", [], func(i):
				if Run.spend(75):
					Run.remove_card(i)
					remove.disabled = true
					refresh.call()))
	v.add_child(remove)
	var leave := UIKit.button("LEAVE", true)
	leave.pressed.connect(_finish)
	v.add_child(leave)

# ---------------------------------------------------------------- rest

func _rest() -> void:
	var v := _fresh()
	v.add_child(UIKit.title("REST", UIKit.MINT))
	var amount := int(round(Run.max_hp * 0.3))
	v.add_child(UIKit.body("HP %d / %d" % [Run.hp, Run.max_hp], 28, UIKit.PINK))
	var heal := UIKit.button("MEDITATE  ·  heal %d" % amount, true)
	heal.pressed.connect(func():
		Run.heal(amount)
		_finish())
	v.add_child(heal)
	var smith := UIKit.button("FORGE  ·  upgrade a card")
	smith.pressed.connect(func():
		Menus.deck_view("UPGRADE WHICH CARD?", [], func(i):
			Run.upgrade_card(i)
			_finish()))
	v.add_child(smith)

# ---------------------------------------------------------------- event

const EVENTS := [
	{"title": "THE WHISPERING WELL", "text": "A well hums with your own voice. Coins glint far below.",
		"a": ["REACH IN  ·  +40 gold, lose 6 HP", {"gold": 40, "hp": -6}],
		"b": ["DRINK  ·  heal 12", {"hp": 12}]},
	{"title": "A WANDERING MONK", "text": "A monk offers to trade a lesson for a little of your life force.",
		"a": ["LEARN  ·  +5 max HP, lose 8 HP", {"max_hp": 5, "hp": -8}],
		"b": ["BOW AND LEAVE", {}]},
	{"title": "MIRROR OF ANOTHER PATH", "text": "Your reflection belongs to a different chakra. It offers you one of its cards.",
		"a": ["TAKE IT  ·  gain an off-class card", {"offcard": 1}],
		"b": ["REFUSE  ·  +15 gold", {"gold": 15}]},
]

func _event() -> void:
	var v := _fresh()
	var e: Dictionary = EVENTS[rng.randi() % EVENTS.size()]
	v.add_child(UIKit.title(e.title, UIKit.BLUE, 34))
	v.add_child(UIKit.body(e.text, 26, UIKit.PALE))
	for key in ["a", "b"]:
		var opt: Array = e[key]
		var b := UIKit.button(opt[0], key == "a", 22)
		var fx: Dictionary = opt[1]
		b.pressed.connect(func(): _apply_event(fx))
		v.add_child(b)

func _apply_event(fx: Dictionary) -> void:
	if fx.has("max_hp"):
		Run.max_hp += int(fx.max_hp)
	if fx.has("gold"):
		Run.add_gold(int(fx.gold))
	if fx.has("hp"):
		if int(fx.hp) < 0:
			Run.damage(-int(fx.hp))
		else:
			Run.heal(int(fx.hp))
	if fx.has("offcard"):
		var ci := (Run.class_index + 1 + rng.randi() % 6) % 7
		Run.add_card(Cards.POOL[ci][rng.randi() % Cards.POOL[ci].size()])
	if Run.hp <= 0:
		queue_free()
		Menus.end_screen(false, "The path took more than you had.")
		return
	_finish()

# ---------------------------------------------------------------- treasure

func _treasure() -> void:
	var v := _fresh()
	v.add_child(UIKit.title("TREASURE", UIKit.GOLD))
	v.add_child(UIKit.body("A sealed chest hums with old light.", 26, UIKit.PALE))
	var open := UIKit.button("OPEN", true)
	open.pressed.connect(func():
		var gold := rng.randi_range(25, 50)
		Run.add_gold(gold)
		var relic: String = Cards.RELICS[rng.randi() % Cards.RELICS.size()]
		var got := ""
		if not Run.relics.has(relic):
			Run.relics.append(relic)
			got = "\nRelic: %s" % relic
		var v2 := _fresh()
		v2.add_child(UIKit.title("+%d GOLD" % gold, UIKit.GOLD))
		if got != "":
			v2.add_child(UIKit.body(got.strip_edges(), 26, UIKit.VIOLET))
		var ok := UIKit.button("CONTINUE", true)
		ok.pressed.connect(_finish)
		v2.add_child(ok))
	v.add_child(open)
