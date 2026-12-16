extends Control
class_name Shoot
## The two tapping games: a fight (they shoot back) and a hunt (they run). Laid over the road
## scene. Emits `done` with what happened: for a fight { won, ran }, for a hunt { meat, bagged }.

signal done(result: Dictionary)

const GOLD := Color(0.92, 0.86, 0.64)

var game: Game
var hunting := false
var group := {}                 # the fight's entry in fights.json
var waiting: Array = []         # attackers still to come
var targets: Array = []         # those on screen: { sprite, kind, hits, clock, x, dead }
var clock := 0.0
var spawn_in := 0.5
var meat := 0
var bagged := {}
var readout: Label
var said: Label
var over := false


func start_fight(rules: Game, name: String) -> void:
	game = rules
	group = game.data.fights.groups[name]
	waiting = group.attackers.duplicate()
	_frame(str(group.title), str(game.data.fights.startText))


func start_hunt(rules: Game) -> void:
	game = rules
	hunting = true
	_frame(str(game.data.hunting.heading), str(game.data.hunting.startText))


func _frame(title: String, hint: String) -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var name := _plate(title, Vector2(8, 8))
	readout = _plate("", Vector2(8, 8)).get_child(0)
	readout.get_parent().position = Vector2(540, 8)
	said = _plate(hint, Vector2(432 - 110, 70)).get_child(0)
	if not hunting:
		var run := Button.new()
		run.text = str(game.data.fights.runLabel)
		run.position = Vector2(740, 56)
		run.add_theme_color_override("font_color", GOLD)
		run.pressed.connect(func(): _finish({won = false, ran = true}))
		add_child(run)


func _plate(text: String, at: Vector2) -> PanelContainer:
	var plate := PanelContainer.new()
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.03, 0.05, 0.04, 0.85)
	box.border_color = Color(0.82, 0.72, 0.42)
	box.set_border_width_all(2)
	box.set_corner_radius_all(8)
	box.set_content_margin_all(8)
	plate.add_theme_stylebox_override("panel", box)
	plate.position = at
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var label := Label.new()
	label.text = text
	label.add_theme_color_override("font_color", GOLD)
	label.add_theme_font_size_override("font_size", 18)
	plate.add_child(label)
	add_child(plate)
	return plate


## One more on the field: an attacker taking cover, or an animal crossing
func _spawn(kind: Dictionary, from_left := false) -> void:
	var creature: bool = hunting or kind.get("sheet", "enemies") == "creatures"
	var size := Vector2(64, 48) if creature else Vector2(48, 64)
	var picture := TextureRect.new()
	var frame := AtlasTexture.new()
	frame.atlas = load("res://assets/%s.png" % ("creatures_hd" if creature else "enemies_hd"))
	picture.texture = frame
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.custom_minimum_size = size * 1.5
	picture.size = size * 1.5
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.flip_h = not from_left
	picture.mouse_filter = Control.MOUSE_FILTER_STOP
	var moving: bool = hunting or kind.get("moves", "cover") != "cover"
	var x := (-80.0 if from_left else 880.0) if moving else randf_range(470, 780)
	picture.position = Vector2(x, randf_range(214, 250) if creature else randf_range(196, 226))
	var target := {sprite = picture, kind = kind, hits = int(kind.hits), clock = 0.0, dead = false, creature = creature, moving = moving,
		heading = 1.0 if from_left else -1.0}
	picture.gui_input.connect(func(event): if event is InputEventMouseButton and event.pressed: _shot(target))
	add_child(picture)
	targets.append(target)
	_pose(target, 0)


func _pose(target: Dictionary, pose: int) -> void:
	var per := 4 if target.creature else 5
	var size := Vector2(64, 48) if target.creature else Vector2(48, 64)
	target.sprite.texture.region = Rect2(0, (int(target.kind.art) * per + pose) * size.y, size.x, size.y)


func _shot(target: Dictionary) -> void:
	if over or target.dead:
		return
	if int(game.state.ammo) < int(game.data.fights.ammoPerShot):
		said.text = str(game.data.fights.outOfAmmo)
		return
	game.state.ammo = int(game.state.ammo) - int(game.data.fights.ammoPerShot)
	target.hits -= 1
	if target.hits > 0:
		target.sprite.modulate = Color(1, 0.6, 0.6)
		return
	target.dead = true
	target.clock = 0.0
	target.sprite.modulate = Color(1, 1, 1)
	_pose(target, 3 if target.creature else 4)
	if hunting:
		meat += int(target.kind.meat)
		bagged[target.kind.name] = int(bagged.get(target.kind.name, 0)) + 1


func _process(delta: float) -> void:
	if over or game == null:
		return
	clock += delta
	spawn_in -= delta
	var alive: Array = targets.filter(func(target): return not target.dead)
	if hunting:
		var animals: Array = game.data.hunting.animals.filter(func(animal): return animal.where == "anywhere" or int(game.state.miles) >= int(game.rules.mojaveMile))
		if spawn_in <= 0.0 and alive.size() < int(game.data.hunting.atOnce):
			spawn_in = randf_range(float(game.data.hunting.spawnMin), float(game.data.hunting.spawnMax))
			var total := 0
			for animal in animals:
				total += int(animal.chance)
			var roll := randi() % total
			for animal in animals:
				if roll < int(animal.chance):
					_spawn(animal, randf() < 0.5)
					break
				roll -= int(animal.chance)
	elif spawn_in <= 0.0 and not waiting.is_empty() and alive.size() < int(group.atOnce):
		spawn_in = 0.9
		_spawn(game.data.fights.enemies[waiting.pop_front()])

	for target in targets.duplicate():
		target.clock += delta
		if target.dead:
			target.sprite.modulate.a = clampf(1.6 - target.clock, 0.0, 1.0)
			if target.clock > 1.6:
				target.sprite.queue_free()
				targets.erase(target)
			continue
		if target.moving:
			target.sprite.position.x += float(target.kind.get("speed", 40)) * 2.0 * target.heading * delta
			_pose(target, int(target.clock * 6.0) % 2)
			var gone: bool = target.sprite.position.x < -120 or target.sprite.position.x > 900
			var reached: bool = not hunting and target.sprite.position.x < 330
			if reached or (hunting and target.kind.get("dangerous", false) and absf(target.sprite.position.x - 300.0) < 6.0):
				_hurt(target)
			if gone or reached:
				target.sprite.queue_free()
				targets.erase(target)
				if reached:
					waiting.append(group.attackers[0])           # it comes round again
		else:
			var aim := float(target.kind.get("aim", 2.0))
			_pose(target, 2 if target.clock > aim * 0.4 else 0)
			if target.clock >= aim:
				target.clock = 0.0
				_pose(target, 3)
				_hurt(target)

	if hunting:
		var left := maxf(float(game.data.hunting.huntSeconds) - clock, 0.0)
		readout.text = "%s %d   %s %d   %s %d lb" % [game.data.hunting.timeLabel, int(ceil(left)), game.data.hunting.ammoLabel, game.state.ammo, game.data.hunting.meatLabel, meat]
		if left <= 0.0 or int(game.state.ammo) < 1:
			_finish({meat = meat, bagged = bagged})
	else:
		var remaining: int = waiting.size() + targets.filter(func(target): return not target.dead).size()
		readout.text = "%s %d   %s %d" % [game.data.fights.ammoLabel, game.state.ammo, game.data.fights.leftLabel, remaining]
		if remaining == 0:
			_finish({won = true, ran = false})
		elif int(game.state.ammo) < 1 or game.status() != "traveling":
			_finish({won = false, ran = false})


## Someone in the caravan is hit
func _hurt(target: Dictionary) -> void:
	var who := game.pick_victim()
	game.change_health(game.state.crew[who], -int(target.kind.get("damage", 8)), "violence")
	said.text = "%s is hit!" % game.members[who].name
	if target.kind.has("wagon"):
		game.state.wagon = maxi(int(game.state.wagon) - int(target.kind.wagon), 0)


func _finish(result: Dictionary) -> void:
	if over:
		return
	over = true
	done.emit(result)
	queue_free()
