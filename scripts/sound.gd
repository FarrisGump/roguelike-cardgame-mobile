extends Node
## Autoload "Sound": a procedural meditation drone (Music bus) and soft chimes (SFX bus).
## Placeholder audio until real music and sound effects exist; it makes the volume settings audible.

const RATE := 22050.0

var _drone: AudioStreamPlayer
var _playback: AudioStreamGeneratorPlayback
var _phase := [0.0, 0.0, 0.0]
var _lfo := 0.0
var _root_hz := 110.0
var _target_hz := 110.0
var _chimes: Array[AudioStreamPlayer] = []
var _chime_cache := {}

func _ready() -> void:
	var gen := AudioStreamGenerator.new()
	gen.mix_rate = RATE
	gen.buffer_length = 0.25
	_drone = AudioStreamPlayer.new()
	_drone.stream = gen
	_drone.bus = "Music"
	_drone.volume_db = -14.0
	add_child(_drone)
	_drone.play()
	_playback = _drone.get_stream_playback()
	for i in 4:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		p.volume_db = -8.0
		add_child(p)
		_chimes.append(p)

## Each chakra gets its own drone note (C D E F G A B, low).
func set_chakra(i: int) -> void:
	_target_hz = [65.41, 73.42, 82.41, 87.31, 98.0, 110.0, 123.47][i]

func _process(_delta: float) -> void:
	if _playback == null:
		return
	var frames := _playback.get_frames_available()
	for f in frames:
		_root_hz = lerpf(_root_hz, _target_hz, 0.0004)
		_lfo += 0.25 / RATE
		var amp := 0.5 + 0.2 * sin(_lfo * TAU)
		var freqs := [_root_hz, _root_hz * 1.5, _root_hz * 2.0]
		var s := 0.0
		for k in 3:
			_phase[k] = fmod(_phase[k] + freqs[k] / RATE, 1.0)
			s += sin(_phase[k] * TAU) * [0.5, 0.25, 0.15][k]
		s *= amp * 0.5
		_playback.push_frame(Vector2(s, s))

## A soft bell. `pitch` 1.0 = A5.
func chime(pitch: float = 1.0, length: float = 1.2) -> void:
	var key := "%0.3f_%0.2f" % [pitch, length]
	if not _chime_cache.has(key):
		_chime_cache[key] = _make_bell(880.0 * pitch, length)
	for p in _chimes:
		if not p.playing:
			p.stream = _chime_cache[key]
			p.play()
			return

func _make_bell(hz: float, length: float) -> AudioStreamWAV:
	var n := int(RATE * length)
	var data := PackedByteArray()
	data.resize(n * 2)
	for i in n:
		var t := i / RATE
		var env := exp(-t * 4.0) * minf(1.0, t * 200.0)
		var s := sin(TAU * hz * t) * 0.6 + sin(TAU * hz * 2.76 * t) * 0.25 * exp(-t * 6.0) + sin(TAU * hz * 5.4 * t) * 0.1 * exp(-t * 10.0)
		data.encode_s16(i * 2, int(clampf(s * env * 0.6, -1.0, 1.0) * 32767.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = int(RATE)
	w.data = data
	return w
