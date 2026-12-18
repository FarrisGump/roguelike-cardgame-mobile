extends Node
## Autoload "Run": state of the current run (class, floor, map, position, HP, gold).
##
## Pacing target: a full run of about 45 minutes, final boss included.
## 7 floors (one per chakra, root to crown). Each floor map is 5 rows plus a boss,
## so a path visits about 2-3 fights, 1-2 other rooms, a rest and the boss: ~6 minutes a floor.
## Fights are meant to be short (about a minute, mobile-sized enemy HP).
## Rough mobile timings (minutes) are in PACE; estimate_run_minutes() adds them up
## so map rules can be tuned against the 45 minute goal.

signal changed
signal died

const SAVE_PATH := "user://run.json"

const FLOORS := 7
const ROWS := 5                 # rows of rooms per floor, before the boss
const COLS := 5
const PACE := {                 # minutes per room type
	"fight": 1.0, "elite": 2.0, "event": 0.5, "shop": 0.7, "rest": 0.3, "treasure": 0.2,
	"boss": 2.0, "final_boss": 4.5,
}

var class_index := 0
var floor_index := 0
var seed_value := 0
var map: Dictionary = {}        # from MapGen.generate
var current := -1               # node id we stand on, -1 = floor start
var visited: Array[int] = []
var max_hp := 70
var hp := 70
var gold := 99
var deck: Array = []
var relics: Array = []
var rooms_cleared := 0
var play_msec := 0              # time spent in this run
var rng := RandomNumberGenerator.new()
# --- dev flags (set from the debug menu)
var in_fight := false          # standing in a fight room (resume into it)
var god_mode := false
var free_move := false          # every uncleared room counts as reachable
var infinite_gold := false

func start(chakra_class: int, run_seed: int = -1) -> void:
	class_index = chakra_class
	seed_value = run_seed if run_seed >= 0 else randi()
	floor_index = 0
	max_hp = 70
	hp = max_hp
	gold = 99
	deck = Cards.starter_deck(chakra_class)
	relics = []
	rooms_cleared = 0
	play_msec = 0
	in_fight = false
	rng.seed = seed_value
	_new_floor()
	save()

func _new_floor() -> void:
	map = MapGen.generate(seed_value + floor_index * 7919, floor_index)
	current = -1
	visited.clear()
	changed.emit()

func next_floor() -> bool:
	if floor_index >= FLOORS - 1:
		return false
	floor_index += 1
	_new_floor()
	save()
	return true

## Rooms you may step into now.
func reachable() -> Array[int]:
	var out: Array[int] = []
	if free_move:
		for n in map.nodes:
			if not visited.has(n.id):
				out.append(n.id)
		return out
	if current == -1:
		for n in map.nodes:
			if n.row == 0:
				out.append(n.id)
	else:
		for id in map.nodes[current].next:
			out.append(id)
	return out

func move_to(id: int) -> void:
	current = id
	visited.append(id)
	changed.emit()

func is_boss(id: int) -> bool:
	return id == map.boss

## Average minutes for one path through a floor map, then for the whole run.
func estimate_run_minutes() -> float:
	var per_floor := 0.0
	var counts := {}
	for n in map.get("nodes", []):
		counts[n.type] = counts.get(n.type, 0) + 1
	var total := 0
	for k in counts:
		if k != "boss":
			total += counts[k]
	for k in counts:
		if k != "boss":
			per_floor += PACE[k] * ROWS * float(counts[k]) / maxf(1.0, float(total))
	return per_floor * FLOORS + PACE.boss * (FLOORS - 1) + PACE.final_boss


func _process(delta: float) -> void:
	if not map.is_empty():
		play_msec += int(delta * 1000.0)

# ---------------------------------------------------------------- hp / gold

func damage(amount: int) -> int:
	if god_mode or amount <= 0:
		return 0
	hp = maxi(0, hp - amount)
	changed.emit()
	if hp == 0:
		died.emit()
	return amount

func heal(amount: int) -> void:
	hp = mini(max_hp, hp + amount)
	changed.emit()

func add_gold(amount: int) -> void:
	gold = maxi(0, gold + amount)
	changed.emit()

func spend(amount: int) -> bool:
	if infinite_gold:
		return true
	if gold < amount:
		return false
	gold -= amount
	changed.emit()
	return true

func add_card(card: String) -> void:
	deck.append(card)
	changed.emit()

func upgrade_card(index: int) -> void:
	if index >= 0 and index < deck.size() and not str(deck[index]).ends_with("+"):
		deck[index] = str(deck[index]) + "+"
		changed.emit()

func remove_card(index: int) -> void:
	if index >= 0 and index < deck.size():
		deck.remove_at(index)
		changed.emit()

## Off-class cards in the deck (they feed the planned Imbalance mechanic).
func off_class_count() -> int:
	var n := 0
	for c in deck:
		var ci := Cards.class_of(str(c))
		if ci >= 0 and ci != class_index:
			n += 1
	return n

# ---------------------------------------------------------------- save / load

func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)

func save() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify({
		"class": class_index, "floor": floor_index, "seed": seed_value, "current": current,
		"visited": visited, "max_hp": max_hp, "hp": hp, "gold": gold, "deck": deck,
		"relics": relics, "rooms": rooms_cleared, "msec": play_msec, "in_fight": in_fight,
	}))

func load_save() -> bool:
	if not has_save():
		return false
	var data = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(data) != TYPE_DICTIONARY:
		return false
	class_index = int(data.class)
	floor_index = int(data.floor)
	seed_value = int(data.seed)
	map = MapGen.generate(seed_value + floor_index * 7919, floor_index)
	current = int(data.current)
	visited.clear()
	for v in data.visited:
		visited.append(int(v))
	max_hp = int(data.max_hp)
	hp = int(data.hp)
	gold = int(data.gold)
	deck = data.deck
	relics = data.relics
	rooms_cleared = int(data.get("rooms", 0))
	in_fight = bool(data.get("in_fight", false))
	play_msec = int(data.get("msec", 0))
	rng.seed = seed_value + floor_index * 31 + visited.size()
	changed.emit()
	return true

func clear_save() -> void:
	if has_save():
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))

func end_run() -> void:
	clear_save()
	map = {}
