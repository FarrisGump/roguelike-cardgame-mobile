extends Control
## First fight encounter (root realm). The alien walks in from the left, a Rootling from the right,
## then the hand is dealt. Portrait: swipe carousel. Landscape: the whole hand across the bottom.
## Class mechanic (The Grounded): every card you keep in hand at end of turn gives 2 Grounded,
## which cuts the next hit you take.
##
## Background swap: art/fight/fight_root_bg.py makes one image per orientation. To use a newer
## stage background, replace the two PNGs in assets/fight/ and set their floor lines in BG below.

const BG := {
	"portrait": {"tex": "res://assets/fight/fight_root_bg_portrait.png", "floor": 404},
	"landscape": {"tex": "res://assets/fight/fight_root_bg_landscape.png", "floor": 180},
}
const SHRINK := {"portrait": 3, "landscape": 5}
const HAND_ROOM := {"portrait": 400.0, "landscape": 400.0}   # screen px kept for the hand under the fighters' feet
const ALIEN_WALK := [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]   # rig walk (clean v5), 12 frames
const ALIEN_IDLE := [12, 13]
const ALIEN_CAST := [14, 15, 16]
const WALK_FPS := 20.0
const WALK_SPEED := 24.0   # world px/s: matches the planted foot (1.2 px per frame at WALK_FPS), so no foot sliding
const EN_WALK := [0, 1, 2, 3]
const EN_IDLE := [4, 5]
const EN_ATTACK := [6, 7, 8]
const EN_HURT := 9
const ENEMY := {"name": "ROOTLING", "hp": 30,
	"moves": [{"id": "bite", "intent": "attack", "dmg": 7, "text": "Bite"},
		{"id": "harden", "intent": "block", "block": 8, "text": "Harden"},
		{"id": "thrash", "intent": "multi", "dmg": 3, "hits": 2, "text": "Thrash"}]}

@onready var container: SubViewportContainer = $World
@onready var world: Node2D = $World/SubViewport/FightWorld
@onready var hand: Control = $UI/Hand
@onready var energy_label: Label = %Energy
@onready var energy_orb: Control = %EnergyOrb
@onready var end_turn: Button = %EndTurn
@onready var draw_label: Label = %DrawPile
@onready var discard_label: Label = %DiscardPile
@onready var banner: Label = %Banner
@onready var alien_info: Label = %AlienInfo
@onready var enemy_info: Label = %EnemyInfo
@onready var intent_label: Label = %IntentLabel
@onready var hint: Label = %Hint
@onready var top_label: Label = %TopLabel
@onready var result_panel: Control = $UI/Result

var landscape := false
var shrink := 2
var alien_x := 0.28
var enemy_x := 0.72
var _alien_anim: Array = ALIEN_IDLE
var _enemy_anim: Array = EN_IDLE
var _anim_t := 0.0

var draw_pile: Array = []
var discard: Array = []
var energy := 3
var max_energy := 3
var hp := 70
var max_hp := 70
var block := 0
var grounded := 0
var en_hp := 30
var en_block := 0
var en_move: Dictionary = {}
var turn := 0
var busy := true
var over := false

func _ready() -> void:
	if Run.map.is_empty():
		Run.start(0)     # opened directly: test run as the root class
	hp = Run.hp
	max_hp = Run.max_hp
	Run.in_fight = true      # a saved run resumes into this fight, not past it
	Run.save()
	_add_pause_button()
	en_hp = ENEMY.hp
	world.enemy_hp = Vector2(en_hp, ENEMY.hp)
	hand.play_requested.connect(_on_play)
	hand.selection_changed.connect(func(_c): _update_hint())
	end_turn.pressed.connect(_end_turn)
	%Continue.pressed.connect(_on_continue)
	result_panel.visible = false
	banner.modulate.a = 0.0
	end_turn.modulate.a = 0.0
	energy_orb.modulate.a = 0.0
	Sound.set_chakra(0)
	get_viewport().size_changed.connect(_apply_layout)
	_apply_layout()
	for id in CardDB.STARTER:
		draw_pile.append(CardDB.get_card(id))
	draw_pile.shuffle()
	_update_ui()
	_intro()

# ---------------- layout ----------------
func _apply_layout() -> void:
	var s := get_viewport_rect().size
	landscape = s.x > s.y
	var key := "landscape" if landscape else "portrait"
	var tex: Texture2D = load(BG[key].tex)
	# zoom in further on unusual screens (tablets) so the art always covers the frame
	shrink = maxi(SHRINK[key], maxi(ceili(s.x / tex.get_width()), ceili(s.y / tex.get_height())))
	container.stretch_shrink = shrink
	var ws := (s / shrink).floor()
	world.world_size = ws
	var fl: float = BG[key].floor
	# where the fighters stand: leave room for the hand below, but never show past the art
	var gy := clampf((s.y - HAND_ROOM[key]) / shrink, ws.y - (tex.get_height() - fl), fl)
	world.ground_y = roundf(gy)
	world.bg.texture = tex
	world.bg.centered = false
	world.bg.position = Vector2(roundf((ws.x - tex.get_width()) / 2.0), roundf(gy - fl))
	world.alien.position.y = world.ground_y
	world.enemy.position.y = world.ground_y
	if not busy or world.alien.position.x > 0:
		world.alien.position.x = roundf(ws.x * alien_x)
		world.enemy.position.x = roundf(ws.x * enemy_x)
	hand.set_landscape(landscape)
	hand.deal_from = Vector2(70, s.y - 40)
	# HUD: energy orb and end turn sit just above the hand (portrait) or beside it (landscape)
	var feet: float = world.ground_y * shrink
	if landscape:
		energy_orb.position = Vector2(60, s.y - 250)
		end_turn.position = Vector2(s.x - end_turn.size.x - 60, s.y - 170)
		draw_label.position = Vector2(40, s.y - 60)
		discard_label.position = Vector2(s.x - 260, s.y - 60)
	else:
		# the strip just under the fighters' feet, either side of the centred card
		energy_orb.position = Vector2(16, feet + 22)
		end_turn.position = Vector2(s.x - end_turn.size.x - 8, feet + 28)
		draw_label.position = Vector2(16, s.y - 40)
		discard_label.position = Vector2(s.x - 216, s.y - 40)

func _process(delta: float) -> void:
	_anim_t += delta
	var f := int(_anim_t * 10.0)
	if _alien_anim == ALIEN_IDLE:
		world.alien.frame = ALIEN_IDLE[int(_anim_t * 1.6) % 2]
	elif _alien_anim == ALIEN_WALK:
		world.alien.frame = ALIEN_WALK[int(_anim_t * WALK_FPS) % ALIEN_WALK.size()]
	else:
		world.alien.frame = _alien_anim[f % _alien_anim.size()]
	if _enemy_anim == EN_IDLE:
		world.enemy.frame = EN_IDLE[int(_anim_t * 2.0) % 2]
	else:
		world.enemy.frame = _enemy_anim[f % _enemy_anim.size()]
	_place_labels()

func _to_screen(p: Vector2) -> Vector2:
	return (p + world.position) * shrink

func _place_labels() -> void:
	var a := _to_screen(Vector2(world.alien.position.x, world.ground_y - world.BAR_UP))
	var e := _to_screen(Vector2(world.enemy.position.x, world.ground_y - world.BAR_UP))
	alien_info.position = a - Vector2(alien_info.size.x / 2, alien_info.size.y + 6)
	enemy_info.position = e - Vector2(enemy_info.size.x / 2, enemy_info.size.y + 6)
	var i := _to_screen(Vector2(world.enemy.position.x, world.ground_y - world.INTENT_UP))
	intent_label.position = i + Vector2(14, -intent_label.size.y / 2)

# ---------------- intro ----------------
func _intro() -> void:
	busy = true
	hand.enabled = false
	var ws: Vector2 = world.world_size
	world.alien.position.x = -20
	world.enemy.position.x = ws.x + 36
	_alien_anim = ALIEN_WALK
	_enemy_anim = EN_WALK
	await get_tree().create_timer(0.3).timeout
	var walk_t: float = (roundf(ws.x * alien_x) + 20.0) / WALK_SPEED
	var tw := create_tween().set_parallel()
	tw.tween_property(world.alien, "position:x", roundf(ws.x * alien_x), walk_t)
	tw.tween_property(world.enemy, "position:x", roundf(ws.x * enemy_x), 1.8).set_delay(maxf(0.0, walk_t - 1.45))
	tw.tween_callback(func(): _alien_anim = ALIEN_IDLE).set_delay(walk_t)
	tw.tween_callback(func():
		_enemy_anim = EN_IDLE
		world.shake(2.0)
		world.burst(world.enemy.position, 10, world.ROCK.slice(2, 6), 40.0)
		Sound.chime(0.7, 0.6)).set_delay(maxf(0.0, walk_t - 1.45) + 1.8)
	await tw.finished
	_show_banner("FIGHT", Color("ffd27a"))
	world.bars_visible = true
	_update_ui()
	await get_tree().create_timer(0.6).timeout
	var t2 := create_tween().set_parallel()
	t2.tween_property(end_turn, "modulate:a", 1.0, 0.3)
	t2.tween_property(energy_orb, "modulate:a", 1.0, 0.3)
	_start_turn()

func _show_banner(txt: String, col: Color) -> void:
	banner.text = txt
	banner.add_theme_color_override("font_color", col)
	banner.pivot_offset = banner.size / 2
	banner.scale = Vector2(1.6, 1.6)
	var tw := create_tween()
	tw.tween_property(banner, "modulate:a", 1.0, 0.12)
	tw.parallel().tween_property(banner, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.7)
	tw.tween_property(banner, "modulate:a", 0.0, 0.3)

# ---------------- turns ----------------
func _start_turn() -> void:
	turn += 1
	block = 0
	energy = max_energy
	_pick_enemy_move()
	await _draw_cards(5)
	busy = false
	hand.enabled = true
	_update_ui()

func _pick_enemy_move() -> void:
	var moves: Array = ENEMY.moves
	if turn == 1:
		en_move = moves[0]
	else:
		var options := moves.filter(func(m): return m.id != en_move.get("id", ""))
		en_move = options.pick_random()
	world.intent = en_move.intent

func _draw_cards(n: int) -> void:
	for i in n:
		if draw_pile.is_empty():
			if discard.is_empty():
				break
			draw_pile = discard.duplicate()
			discard.clear()
			draw_pile.shuffle()
		if hand.cards.size() >= 10:
			break
		var c := Card.new()
		c.setup(draw_pile.pop_back())
		hand.add_card(c)
		Sound.chime(1.8 + i * 0.1, 0.12)
		_update_ui()
		await get_tree().create_timer(0.09).timeout

func _end_turn() -> void:
	if busy or over:
		return
	busy = true
	hand.enabled = false
	hand.deselect()
	# The Grounded: cards held back become Grounded
	var kept: int = hand.cards.size()
	if kept > 0:
		grounded += kept * 2
		_float_text(world.alien.position + Vector2(0, -60), "+%d GROUNDED" % (kept * 2), Color("ffd27a"))
		world.ring(world.alien.position, Color("ffd27a"), 50.0, 0.6)
	for c in hand.cards.duplicate():
		hand.remove_card(c)
		_discard_card(c)
	_update_ui()
	await get_tree().create_timer(0.5).timeout
	en_block = 0
	await _enemy_act()
	if over:
		return
	_start_turn()

func _enemy_act() -> void:
	var m := en_move
	world.intent = ""
	intent_label.text = ""
	if m.intent == "block":
		_enemy_anim = [EN_IDLE[1]]
		en_block += m.block
		world.slabs(world.enemy.position.x - 40)
		world.ring(world.enemy.position, Color("5f9ee8"), 45.0, 0.5)
		_float_text(world.enemy.position + Vector2(0, -60), "+%d BLOCK" % m.block, Color("bfe0ff"))
		Sound.chime(0.9, 0.4)
		await get_tree().create_timer(0.7).timeout
		_enemy_anim = EN_IDLE
	else:
		for h in m.get("hits", 1):
			_enemy_anim = [EN_ATTACK[0]]
			await get_tree().create_timer(0.25).timeout
			_enemy_anim = [EN_ATTACK[1]]
			var home: float = world.enemy.position.x
			var tw := create_tween()
			tw.tween_property(world.enemy, "position:x", world.alien.position.x + 44, 0.12)
			await tw.finished
			_hurt_alien(m.dmg)
			if over:
				return
			_enemy_anim = [EN_ATTACK[2]]
			var tb := create_tween()
			tb.tween_property(world.enemy, "position:x", home, 0.25).set_trans(Tween.TRANS_QUAD)
			await tb.finished
		_enemy_anim = EN_IDLE
	_update_ui()
	await get_tree().create_timer(0.3).timeout

func _hurt_alien(dmg: int) -> void:
	var cut := mini(grounded, dmg)
	grounded -= cut
	dmg -= cut
	if cut > 0:
		_float_text(world.alien.position + Vector2(-14, -50), "-%d" % cut, Color("ffd27a"))
		grounded = 0          # Grounded cuts one hit, then it is spent
	var absorbed := mini(block, dmg)
	block -= absorbed
	dmg -= absorbed
	hp -= dmg
	world.burst(world.alien.position + Vector2(0, -30), 8, [Color.WHITE, Color("ffb3c1"), Color("d9577a")], 50.0, 0.0, 60.0)
	world.shake(3.0 if dmg > 0 else 1.0)
	_flash(world.alien)
	Settings.buzz(40)
	Sound.chime(0.5, 0.3)
	_float_text(world.alien.position + Vector2(8, -56), str(dmg) if dmg > 0 else "BLOCKED", Color("ffb3c1") if dmg > 0 else Color("bfe0ff"), dmg > 0)
	_update_ui()
	if hp <= 0:
		_lose()

func _flash(s: Sprite2D) -> void:
	s.modulate = Color(3, 3, 3)
	create_tween().tween_property(s, "modulate", Color.WHITE, 0.15)

# ---------------- playing cards ----------------
func _on_play(card: Card) -> void:
	if busy or over:
		return
	var d := card.data
	if d.cost > energy:
		_float_text(world.alien.position + Vector2(0, -70), "NOT ENOUGH ENERGY", Color("b8ffe0"))
		energy_orb.pivot_offset = energy_orb.size / 2
		var tw := create_tween()
		tw.tween_property(energy_orb, "scale", Vector2(1.2, 1.2), 0.08)
		tw.tween_property(energy_orb, "scale", Vector2.ONE, 0.12)
		return
	busy = true
	energy -= d.cost
	hand.remove_card(card)
	_update_ui()
	# the card rises and fades while its effect plays
	card.target_pos = card.position + card.pivot_offset + Vector2(0, -120)
	card.target_alpha = 0.0
	match d.fx:
		"stomp": await _fx_stomp(d)
		"bedrock": await _fx_bedrock(d)
		"quake": await _fx_quake(d)
		"stillness": await _fx_stillness(d)
	discard.append(d)
	card.queue_free()
	_update_ui()
	if not over:
		busy = false

func _discard_card(c: Card) -> void:
	discard.append(c.data)
	c.target_pos = Vector2(get_viewport_rect().size.x - 70, get_viewport_rect().size.y - 40)
	c.target_scale = 0.6
	c.target_alpha = 0.0
	get_tree().create_timer(0.4).timeout.connect(c.queue_free)

func _cast() -> void:
	_alien_anim = [ALIEN_CAST[0]]
	await get_tree().create_timer(0.08).timeout
	_alien_anim = [ALIEN_CAST[1]]
	await get_tree().create_timer(0.08).timeout
	_alien_anim = [ALIEN_CAST[2]]

func _fx_stomp(d: Dictionary) -> void:
	var home: float = world.alien.position.x
	_alien_anim = ALIEN_WALK
	var tw := create_tween()
	tw.tween_property(world.alien, "position:x", world.enemy.position.x - 40, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(world.alien, "position:y", world.ground_y - 8, 0.11).set_ease(Tween.EASE_OUT)
	tw.tween_property(world.alien, "position:y", world.ground_y, 0.11).set_delay(0.11).set_ease(Tween.EASE_IN)
	await tw.finished
	_alien_anim = [ALIEN_CAST[2]]
	world.burst(Vector2(world.enemy.position.x - 18, world.ground_y), 14, world.ROCK.slice(2, 7), 70.0)
	_hit_enemy(d.dmg)
	var tb := create_tween()
	tb.tween_property(world.alien, "position:x", home, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	await tb.finished
	_alien_anim = ALIEN_IDLE

func _fx_bedrock(d: Dictionary) -> void:
	await _cast()
	world.slabs(world.alien.position.x)
	world.burst(Vector2(world.alien.position.x + 20, world.ground_y), 8, world.ROCK.slice(3, 7), 40.0)
	world.ring(world.alien.position + Vector2(0, -2), Color("bfe0ff"), 35.0, 0.5)
	block += d.block
	_float_text(world.alien.position + Vector2(0, -60), "+%d BLOCK" % d.block, Color("bfe0ff"))
	Sound.chime(1.0, 0.4)
	_update_ui()
	await get_tree().create_timer(0.45).timeout
	_alien_anim = ALIEN_IDLE

func _fx_quake(d: Dictionary) -> void:
	await _cast()
	var a := Vector2(world.alien.position.x + 10, world.ground_y + 2)
	var b := Vector2(world.enemy.position.x + 6, world.ground_y + 2)
	world.crack(a, b, 0.32)
	world.shake(1.5)
	Sound.chime(0.45, 0.6)
	await get_tree().create_timer(0.32).timeout
	for i in 3:
		world.burst(Vector2(world.enemy.position.x + randf_range(-12, 12), world.ground_y), 12, world.ROCK.slice(3, 7), 110.0, 1.0, 220.0, 2)
	world.ring(Vector2(world.enemy.position.x, world.ground_y), Color("ffd27a"), 70.0, 0.5)
	_hit_enemy(d.dmg, 4.0)
	await get_tree().create_timer(0.4).timeout
	_alien_anim = ALIEN_IDLE

func _fx_stillness(d: Dictionary) -> void:
	_alien_anim = ALIEN_IDLE
	for i in 3:
		world.ring(world.alien.position + Vector2(0, -2), Color("b8ffe0") if i % 2 == 0 else Color("4fd6a8"), 30.0, 0.8, 6.0)
		Sound.chime(1.3 + i * 0.25, 0.5)
		await get_tree().create_timer(0.12).timeout
	world.burst(world.alien.position + Vector2(0, -34), 10, [Color("b8ffe0"), Color("4fd6a8"), Color.WHITE], 25.0, 0.0, -20.0)
	grounded += d.grounded
	_float_text(world.alien.position + Vector2(0, -60), "+%d GROUNDED" % d.grounded, Color("ffd27a"))
	_update_ui()
	await _draw_cards(d.draw)

func _hit_enemy(dmg: int, shake := 2.0) -> void:
	var absorbed := mini(en_block, dmg)
	en_block -= absorbed
	dmg -= absorbed
	en_hp = maxi(0, en_hp - dmg)
	world.shake(shake)
	_enemy_anim = [EN_HURT]
	get_tree().create_timer(0.14).timeout.connect(func(): if not over: _enemy_anim = EN_IDLE)
	Settings.buzz(25)
	Sound.chime(0.6, 0.25)
	_float_text(world.enemy.position + Vector2(-6, -56), str(dmg) if dmg > 0 else "BLOCKED", Color.WHITE if dmg > 0 else Color("bfe0ff"), dmg > 0)
	_update_ui()
	if en_hp <= 0:
		_win()

func _float_text(world_pos: Vector2, txt: String, col: Color, big := false) -> void:
	var l := Label.new()
	l.text = txt
	l.add_theme_font_size_override("font_size", 48 if big else 26)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color("1b1733"))
	l.add_theme_constant_override("outline_size", 10)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	$UI/Floaters.add_child(l)
	l.reset_size()
	var p := _to_screen(world_pos) - l.size / 2
	l.position = p
	l.pivot_offset = l.size / 2
	l.scale = Vector2(1.5, 1.5) if big else Vector2.ONE
	var tw := create_tween().set_parallel()
	tw.tween_property(l, "scale", Vector2.ONE, 0.15)
	tw.tween_property(l, "position:y", p.y - 60, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(l, "modulate:a", 0.0, 0.3).set_delay(0.6)
	tw.chain().tween_callback(l.queue_free)

# ---------------- end ----------------
func _win() -> void:
	over = true
	busy = true
	hand.enabled = false
	world.intent = ""
	Run.hp = hp
	var gold := randi_range(12, 18)
	Run.gold += gold
	await get_tree().create_timer(0.3).timeout
	# the Rootling crumbles into rock chips
	for i in 4:
		world.burst(world.enemy.position + Vector2(randf_range(-14, 14), randf_range(-30, -4)), 12, world.ROCK.slice(1, 7), 70.0, 0.0, 200.0, 2)
		world.shake(2.0)
		await get_tree().create_timer(0.08).timeout
	var tw := create_tween()
	tw.tween_property(world.enemy, "modulate:a", 0.0, 0.25)
	world.bars_visible = false
	for c in hand.cards.duplicate():
		hand.remove_card(c)
		c.queue_free()
	await tw.finished
	world.enemy.visible = false
	_show_banner("VICTORY", Color("b8ffe0"))
	await get_tree().create_timer(0.9).timeout
	%ResultTitle.text = "VICTORY"
	%ResultText.text = "The Rootling crumbles back into the earth.\n+%d gold" % gold
	%Continue.text = "CONTINUE"
	_show_result()

func _lose() -> void:
	over = true
	busy = true
	hand.enabled = false
	Run.hp = 0
	_alien_anim = [ALIEN_IDLE[1]]
	var tw := create_tween()
	tw.tween_property(world.alien, "modulate:a", 0.25, 0.6)
	await tw.finished
	%ResultTitle.text = "YOU FELL"
	%ResultText.text = "The root realm holds you. Breathe, and begin again."
	%Continue.text = "MAIN MENU"
	_show_result()

func _show_result() -> void:
	end_turn.visible = false
	result_panel.visible = true
	result_panel.modulate.a = 0.0
	create_tween().tween_property(result_panel, "modulate:a", 1.0, 0.3)

## II button, top right: opens the shared pause menu (resume, deck, settings, save & quit).
func _add_pause_button() -> void:
	var b := Button.new()
	b.text = "II"
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	b.custom_minimum_size = Vector2(64, 60)
	b.anchor_left = 1.0
	b.anchor_right = 1.0
	b.offset_left = -84.0
	b.offset_right = -16.0
	b.offset_top = 16.0
	b.offset_bottom = 76.0
	b.pressed.connect(func(): Sound.chime(1.0, 0.5))
	b.pressed.connect(open_pause)
	$UI.add_child(b)

func open_pause() -> void:
	if not Menus.is_open() and not over:
		Run.hp = hp
		Menus.pause_menu()

func _on_continue() -> void:
	Sound.chime(1.0, 0.8)
	Run.in_fight = false
	if hp <= 0:
		Run.end_run()
		Transition.change_scene("res://scenes/main_menu.tscn")
	else:
		Run.rooms_cleared += 1
		Run.save()
		Transition.change_scene("res://scenes/map.tscn")

# ---------------- HUD ----------------
func _update_ui() -> void:
	world.alien_hp = Vector2(maxi(hp, 0), max_hp)
	world.enemy_hp = Vector2(en_hp, ENEMY.hp)
	world.alien_block = block
	world.enemy_block = en_block
	var a := "%d/%d" % [maxi(hp, 0), max_hp]
	if block > 0:
		a = "[%d]  " % block + a
	alien_info.text = ("GROUNDED %d\n" % grounded if grounded > 0 else "") + a
	enemy_info.text = ("[%d]  " % en_block if en_block > 0 else "") + "%d/%d" % [en_hp, ENEMY.hp]
	alien_info.visible = world.bars_visible
	enemy_info.visible = world.bars_visible
	if world.intent == "" or en_move.is_empty():
		intent_label.text = ""
	elif en_move.intent == "block":
		intent_label.text = ""
	elif en_move.intent == "multi":
		intent_label.text = "%dx%d" % [en_move.dmg, en_move.hits]
	else:
		intent_label.text = str(en_move.dmg)
	energy_label.text = "%d/%d" % [energy, max_energy]
	draw_label.text = "DRAW %d" % draw_pile.size()
	discard_label.text = "DISCARD %d" % discard.size()
	for c in hand.cards:
		c.playable = c.data.cost <= energy
	end_turn.disabled = busy
	top_label.text = "MULADHARA  ·  %s" % ENEMY.name
	_update_hint()

func _update_hint() -> void:
	if hand.cards.is_empty() or busy:
		hint.text = ""
	elif hand.selected:
		hint.text = "tap again or swipe up to play"
	elif landscape:
		hint.text = "tap a card"
	else:
		hint.text = "slide to browse  ·  tap a card"
