class_name Chakras
## The seven chakras = the seven classes. Ramps come from the "Seven chakra floors" design doc
## (shadow, dark, base, bright, glow). `point` is where the chakra glows on the 64x64 sprite (smooth-skin front-view meditation, assets/alien_meditate3d_sheet.png).
## `ring` picks the ripple style in ripple_rings.gd.

const LIST := [
	{"name": "MULADHARA", "title": "Root", "element": "Earth", "ring": "root",
		"class": "The Grounded", "mechanic": "Grounding",
		"desc": "Stillness is strength. Cards you hold back turn into Grounded, cutting the next hit you take.",
		"ramp": [Color("4a1030"), Color("a01c3c"), Color("e8303a"), Color("ff6a3d"), Color("ffd27a")],
		"floor": "The Buried Foundation", "boss": "The Fear",
		"point": Vector2(31, 53)},
	{"name": "SVADHISTHANA", "title": "Sacral", "element": "Water", "ring": "sacral",
		"class": "The Tidecaller", "mechanic": "Tide",
		"desc": "Flow, don't force. The tide turns each turn: high tide empowers water cards, low tide empowers strikes.",
		"ramp": [Color("1d3d5c"), Color("1f8a8a"), Color("ff7a3d"), Color("ffa65c"), Color("ffe0b0")],
		"floor": "The Tidal Grotto", "boss": "The Guilt",
		"point": Vector2(31, 49)},
	{"name": "MANIPURA", "title": "Solar Plexus", "element": "Fire", "ring": "solar",
		"class": "The Forgeborn", "mechanic": "Heat",
		"desc": "Power with control. Attacks build Heat; at 10 you Ignite and your next card plays twice.",
		"ramp": [Color("6b2a10"), Color("c46a10"), Color("f5b70a"), Color("ffe14d"), Color("fffbd0")],
		"floor": "The Jewel Forge", "boss": "The Shame",
		"point": Vector2(31, 45)},
	{"name": "ANAHATA", "title": "Heart", "element": "Air", "ring": "heart",
		"class": "The Kindred", "mechanic": "Bond",
		"desc": "Connection. Cards played in matching pairs link, and the second echoes the first.",
		"ramp": [Color("0f4a3c"), Color("18a058"), Color("5ee06a"), Color("ff8fb1"), Color("e8ffd8")],
		"floor": "The Unstruck Garden", "boss": "The Grief",
		"point": Vector2(31, 41)},
	{"name": "VISHUDDHA", "title": "Throat", "element": "Sound", "ring": "throat",
		"class": "The Resonant", "mechanic": "Resonance",
		"desc": "Speak in order. Play cards in rising cost to build a chord; a full chord releases a sonic blast.",
		"ramp": [Color("142e7a"), Color("1f78e0"), Color("2fd4e8"), Color("a8f4ff"), Color("ffffff")],
		"floor": "The Resonant Spires", "boss": "The Lies",
		"point": Vector2(31, 35)},
	{"name": "AJNA", "title": "Third Eye", "element": "Light", "ring": "third_eye",
		"class": "The Seer", "mechanic": "Foresight",
		"desc": "Look past what you see. Read enemy intents two turns ahead and Scry hidden cards.",
		"ramp": [Color("22105c"), Color("4a2bd6"), Color("9b4dff"), Color("ff4fd8"), Color("7ff4ff")],
		"floor": "The Observatory of Mirrors", "boss": "The Illusion",
		"point": Vector2(31, 18)},
	{"name": "SAHASRARA", "title": "Crown", "element": "Thought", "ring": "crown",
		"class": "The Unbound", "mechanic": "Release",
		"desc": "Let go to win. Exhausting cards gathers Lotus points; seven opens the gate.",
		"ramp": [Color("3a1e6e"), Color("9b6be8"), Color("f0c8ff"), Color("ffe68a"), Color("ffffff")],
		"floor": "The Thousand-Petal Gate", "boss": "The Attachment",
		"point": Vector2(31, 6)},
]

static func color(i: int) -> Color:
	return LIST[i].ramp[2]

static func ramp(i: int, step: int) -> Color:
	return LIST[i].ramp[step]

static func random_index(exclude: int = -1) -> int:
	var i := randi() % LIST.size()
	while i == exclude:
		i = randi() % LIST.size()
	return i
