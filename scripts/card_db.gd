class_name CardDB
## Card definitions. Root class (The Grounded) starter deck for now.
## type: attack / skill / power. fx: which effect fight_world.gd plays.

const CARDS := {
	"stomp": {"name": "STOMP", "type": "attack", "cost": 1, "dmg": 6,
		"text": "Deal 6 damage.", "art": "stomp", "fx": "stomp"},
	"bedrock": {"name": "BEDROCK", "type": "skill", "cost": 1, "block": 5,
		"text": "Gain 5 Block.", "art": "bedrock", "fx": "bedrock"},
	"quake": {"name": "QUAKE", "type": "attack", "cost": 2, "dmg": 11,
		"text": "Deal 11 damage.", "art": "quake", "fx": "quake"},
	"stillness": {"name": "STILL", "type": "skill", "cost": 0, "grounded": 3, "draw": 1,
		"text": "+3 Grounded\nDraw 1", "art": "stillness", "fx": "stillness"},
}

const STARTER := ["stomp", "stomp", "stomp", "stomp", "bedrock", "bedrock", "bedrock", "bedrock", "quake", "stillness"]

static func get_card(id: String) -> Dictionary:
	var d: Dictionary = CARDS[id].duplicate()
	d.id = id
	return d
