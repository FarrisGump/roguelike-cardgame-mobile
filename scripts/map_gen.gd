class_name MapGen
## Branching floor map in the spirit of classic roguelike deckbuilders:
## a few non-crossing paths climb from the bottom row to a single boss.
##
## Room rules per row (row 0 is the bottom):
##   0  fight (everyone starts with a fight)
##   1  fight or event
##   2-3 mixed: fight, event, shop, elite (no elite before row 2)
##   2  one random room in this row becomes treasure
##   4  rest (always rest before the boss)
## 5 rows keeps a floor at about 6 minutes, so 7 floors make a ~45 minute run (see run_state.gd).
## No shop or elite twice in a row on one path.

const PATHS := 4

static func generate(seed_value: int, floor_index: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var rows: int = 5
	var cols: int = 5
	var grid := {}          # Vector2i(row, col) -> true
	var edges := {}         # "r,c->r2,c2" -> true
	var starts := []
	for p in PATHS:
		var c := rng.randi_range(0, cols - 1)
		if p == 1:
			while c in starts:   # at least two different starting rooms
				c = rng.randi_range(0, cols - 1)
		starts.append(c)
		grid[Vector2i(0, c)] = true
		for r in range(rows - 1):
			var options := []
			for dc in [-1, 0, 1]:
				var c2: int = c + dc
				if c2 < 0 or c2 >= cols:
					continue
				# paths may not cross: (r,c)->(r+1,c2) crosses (r,c2)->(r+1,c)
				if dc != 0 and edges.has(_key(r, c2, r + 1, c)):
					continue
				options.append(c2)
			var nc: int = options[rng.randi_range(0, options.size() - 1)]
			edges[_key(r, c, r + 1, nc)] = true
			grid[Vector2i(r + 1, nc)] = true
			c = nc
	# build node list
	var nodes := []
	var index := {}
	var cells := grid.keys()
	cells.sort_custom(func(a, b): return a.x < b.x or (a.x == b.x and a.y < b.y))
	for cell in cells:
		var jitter := Vector2(rng.randf_range(-3.0, 3.0), rng.randf_range(-2.0, 2.0))
		index[cell] = nodes.size()
		nodes.append({"id": nodes.size(), "row": cell.x, "col": cell.y, "type": "fight",
			"jitter": jitter, "next": [], "prev": []})
	for k in edges:
		var parts: PackedStringArray = k.split("->")
		var a := _cell(parts[0])
		var b := _cell(parts[1])
		var ia: int = index[a]
		var ib: int = index[b]
		if not ib in nodes[ia].next:
			nodes[ia].next.append(ib)
			nodes[ib].prev.append(ia)
	var boss_id := nodes.size()
	for n in nodes:
		if n.row == rows - 1:
			n.next.append(boss_id)
	nodes.append({"id": boss_id, "row": rows, "col": 2, "type": "boss", "jitter": Vector2.ZERO, "next": [], "prev": []})
	# room types, row by row so we can look at the room below
	for n in nodes:
		if n.type == "boss":
			continue
		n.type = _roll(rng, n.row, nodes, n)
	# one treasure in row 2
	var mid := nodes.filter(func(n): return n.row == 2)
	if not mid.is_empty():
		mid[rng.randi_range(0, mid.size() - 1)].type = "treasure"
	return {"nodes": nodes, "boss": boss_id, "rows": rows, "cols": cols, "floor": floor_index}

static func _roll(rng: RandomNumberGenerator, row: int, nodes: Array, n: Dictionary) -> String:
	if row == 0:
		return "fight"
	if row == 4:
		return "rest"
	var table: Dictionary
	if row == 1:
		table = {"fight": 60, "event": 40}
	else:
		table = {"fight": 42, "event": 24, "shop": 14, "elite": 20}
	for attempt in 6:
		var t := _weighted(rng, table)
		var clash := false
		for pid in n.prev:
			if nodes[pid].type == t and t in ["shop", "elite"]:
				clash = true
		if not clash:
			return t
	return "fight"

static func _weighted(rng: RandomNumberGenerator, table: Dictionary) -> String:
	var total := 0
	for k in table:
		total += table[k]
	var r := rng.randi_range(1, total)
	for k in table:
		r -= table[k]
		if r <= 0:
			return k
	return "fight"

static func _key(r: int, c: int, r2: int, c2: int) -> String:
	return "%d,%d->%d,%d" % [r, c, r2, c2]

static func _cell(s: String) -> Vector2i:
	var p := s.split(",")
	return Vector2i(int(p[0]), int(p[1]))
