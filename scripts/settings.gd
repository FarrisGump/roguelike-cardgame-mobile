extends Node
## Autoload "Settings": player preferences, saved to user://settings.cfg.

signal changed

const PATH := "user://settings.cfg"

var music_volume := 0.7       ## 0..1
var sfx_volume := 0.8         ## 0..1
var screen_shake := true
var vibration := true
var reduced_motion := false

func _ready() -> void:
	_ensure_bus("Music")
	_ensure_bus("SFX")
	load_settings()
	apply()

func _ensure_bus(bus_name: String) -> void:
	if AudioServer.get_bus_index(bus_name) == -1:
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, bus_name)
		AudioServer.set_bus_send(i, "Master")

func apply() -> void:
	_set_bus_volume("Music", music_volume)
	_set_bus_volume("SFX", sfx_volume)
	changed.emit()

func _set_bus_volume(bus_name: String, v: float) -> void:
	var i := AudioServer.get_bus_index(bus_name)
	AudioServer.set_bus_mute(i, v <= 0.001)
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v, 0.001)))

func set_value(key: String, value) -> void:
	set(key, value)
	apply()
	save_settings()

func load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(PATH) != OK:
		return
	music_volume = cfg.get_value("audio", "music_volume", music_volume)
	sfx_volume = cfg.get_value("audio", "sfx_volume", sfx_volume)
	screen_shake = cfg.get_value("feel", "screen_shake", screen_shake)
	vibration = cfg.get_value("feel", "vibration", vibration)
	reduced_motion = cfg.get_value("feel", "reduced_motion", reduced_motion)

func save_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("audio", "music_volume", music_volume)
	cfg.set_value("audio", "sfx_volume", sfx_volume)
	cfg.set_value("feel", "screen_shake", screen_shake)
	cfg.set_value("feel", "vibration", vibration)
	cfg.set_value("feel", "reduced_motion", reduced_motion)
	cfg.save(PATH)

func buzz(ms: int = 60) -> void:
	if vibration:
		Input.vibrate_handheld(ms)
