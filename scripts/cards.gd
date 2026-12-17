class_name Cards
## Placeholder card data so the run loop (rewards, shop, rest upgrades, deck view) works end to end.
## Names follow each chakra class; numbers and effects come later with the combat system.

const STARTER := ["Strike", "Strike", "Strike", "Strike", "Strike", "Guard", "Guard", "Guard", "Guard"]
const SIGNATURE := ["Take Root", "Turning Tide", "Stoke", "Open Heart", "Echo", "Glimpse", "Let Go"]
const POOL := [
	["Bedrock", "Quake Step", "Stone Skin", "Deep Roots", "Landslide", "Still Mountain"],
	["Undertow", "Ripple", "Riptide", "Mist Veil", "Flood", "Moon Pull"],
	["Ember Jab", "Kindle", "Forge Strike", "Sun Flare", "Temper", "Inferno"],
	["Mend", "Kinship", "Warm Ward", "Shared Breath", "Embrace", "Heartbeat"],
	["Hum", "Shatter Note", "Chorus", "Feedback", "Overtone", "Silence"],
	["Insight", "Third Look", "Omen", "Mind's Eye", "Prophecy", "Clarity"],
	["Unravel", "Drift", "Ascend", "Release", "Void Step", "Thousand Petals"],
]
const RELICS := ["Prayer Beads", "Singing Bowl", "Lotus Seed", "Obsidian Shard", "Feather of Ma'at",
	"Copper Bell", "Moon Pearl", "Sandalwood Charm", "Star Map", "Ember Locket"]

static func starter_deck(class_index: int) -> Array:
	var d: Array = STARTER.duplicate()
	d.append(SIGNATURE[class_index])
	return d

## Three different reward cards; off-class picks show up now and then.
static func reward_choices(class_index: int, rng: RandomNumberGenerator) -> Array:
	var out: Array = []
	var guard := 0
	while out.size() < 3 and guard < 50:
		guard += 1
		var ci := class_index if rng.randf() < 0.8 else rng.randi() % 7
		var c: String = POOL[ci][rng.randi() % POOL[ci].size()]
		if not out.has(c):
			out.append(c)
	return out

static func class_of(card: String) -> int:
	var base := card.trim_suffix("+")
	for i in POOL.size():
		if POOL[i].has(base) or SIGNATURE[i] == base:
			return i
	return -1
