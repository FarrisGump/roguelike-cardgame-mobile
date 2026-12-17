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

func start(chakra_class: int, run_seed: int = -1) -> void:
	class_index = chakra_class
	seed_value = run_seed if run_seed >= 0 else randi()
	floor_index = 0
	hp = max_hp
	gold = 99
	_new_floor()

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
	return true

## Rooms you may step into now.
func reachable() -> Array[int]:
	var out: Array[int] = []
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
