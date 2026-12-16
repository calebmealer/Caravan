extends Node
## Runs the game from the top: the title, hiring a crew, then the road.
## The road scene is always there behind the screens, as it is in the web version.

const GREEN := Color(0.36, 1.0, 0.54)
const DIM := Color(0.22, 0.6, 0.34)
const PANEL := Color(0.02, 0.09, 0.05, 0.94)

var data := {}
var trail: Node2D
var ui: CanvasLayer
var screen: Control
var chosen: Array[int] = []
var looking := 1
var game: Game                  # the rules, and the journey so far (game.state)
var state := {}
var pending: Array[Callable] = []    # screens still to show before the caravan moves on
var banner := ""               # the day's news, shown on the road
var traveling := false
var day_clock := 0.0
var hud: Control
var bought := {}                # what's been bought on this visit to a store, so it can be put back

const SAVE := "user://journey.json"
const MONTHS := ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
const MONTH_DAYS := [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


func _ready() -> void:
	for name in ["crew", "rules", "text", "trail", "store", "events"]:
		data[name] = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % name))
	game = Game.new(data)
	trail = Node2D.new()
	trail.set_script(load("res://scripts/trail.gd"))
	add_child(trail)
	ui = CanvasLayer.new()
	add_child(ui)
	show_title()


# ---- Pieces every screen is made of ---------------------------------------------------

func _clear() -> void:
	if screen:
		screen.queue_free()
	screen = Control.new()
	screen.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.add_child(screen)


func _label(text: String, size := 22, color := GREEN) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	return label


func _box(color := PANEL, border := GREEN) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.border_color = border
	box.set_border_width_all(2)
	box.set_corner_radius_all(10)
	box.set_content_margin_all(12)
	return box


func _button(text: String, pressed: Callable, size := 22, margin := 12) -> Button:
	var button := Button.new()
	button.text = text
	button.add_theme_font_size_override("font_size", size)
	for state in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		button.add_theme_color_override(state, GREEN)
	button.add_theme_color_override("font_disabled_color", DIM.darkened(0.4))
	button.add_theme_stylebox_override("normal", _box(Color(0, 0, 0, 0.35), DIM))
	button.add_theme_stylebox_override("hover", _box(Color(0.1, 0.3, 0.16, 0.8), GREEN))
	button.add_theme_stylebox_override("pressed", _box(Color(0.2, 0.6, 0.32, 0.8), GREEN))
	button.add_theme_stylebox_override("disabled", _box(Color(0, 0, 0, 0.2), DIM.darkened(0.5)))
	button.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	for look in ["normal", "hover", "pressed", "disabled"]:
		var box: StyleBoxFlat = button.get_theme_stylebox(look)
		box.set_content_margin_all(margin)
		box.content_margin_left = margin + 8
		box.content_margin_right = margin + 8
	button.pressed.connect(pressed)
	return button


func _panel(heading: String, note := "") -> VBoxContainer:
	_clear()
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _box())
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.offset_left = 10
	panel.offset_top = 10
	panel.offset_right = -10
	panel.offset_bottom = -10
	screen.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 6)
	panel.add_child(column)
	var head := HBoxContainer.new()
	column.add_child(head)
	var title := _label(heading.to_upper(), 28)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	if note:
		head.add_child(_label(note, 20))
	var rule := ColorRect.new()
	rule.color = GREEN
	rule.custom_minimum_size = Vector2(0, 2)
	column.add_child(rule)
	return column


## One standing figure from the crew sheet
func _figure(person: int, scale := 2.0) -> TextureRect:
	var frame := AtlasTexture.new()
	frame.atlas = load("res://assets/crew_hd.png")
	frame.region = Rect2(0, (person * 11 + 8) * 64, 32, 64)
	var picture := TextureRect.new()
	picture.texture = frame
	picture.custom_minimum_size = Vector2(32, 64) * scale
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE           # (or it insists on the picture's full size)
	picture.stretch_mode = TextureRect.STRETCH_SCALE
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return picture


# ---- The title ------------------------------------------------------------------------

func show_title() -> void:
	_clear()
	var column := VBoxContainer.new()
	column.position = Vector2(232, 20)
	column.size = Vector2(400, 0)
	column.add_theme_constant_override("separation", 10)
	screen.add_child(column)
	var name := _label("CARAVAN TRAIL", 56)
	name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name.add_theme_color_override("font_outline_color", Color(0, 0.12, 0.05))
	name.add_theme_constant_override("outline_size", 10)
	column.add_child(name)
	if FileAccess.file_exists(SAVE):
		column.add_child(_button("Continue journey", continue_journey, 26))
	column.add_child(_button("New journey", func(): chosen = []; show_hire(), 26))
	var foot := _label(str(data.text.get("titleFooter", "")), 16)
	foot.position = Vector2(232, 372)
	foot.size = Vector2(400, 0)
	foot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	screen.add_child(foot)


# ---- Hiring ---------------------------------------------------------------------------

func show_hire() -> void:
	var roster: Array = data.crew.roster
	var need := int(data.crew.hireCount)
	if chosen.is_empty():
		for name in data.crew.defaultCrew.slice(1):
			for index in roster.size():
				if roster[index].name == name:
					chosen.append(index)
	var column := _panel(data.crew.hireHeading, str(data.crew.hirePicked).replace("{n}", str(chosen.size())).replace("{total}", str(need)))
	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 16)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(body)

	# The hands looking for work, down the left
	var names := VBoxContainer.new()
	names.custom_minimum_size = Vector2(250, 0)
	names.add_theme_constant_override("separation", 2)
	body.add_child(names)
	for index in range(1, roster.size()):
		var mark := "[x] " if chosen.has(index) else "[  ] "
		var row := _button("%s%s   %s" % [mark, roster[index].name, roster[index].get("role", "")], func(): looking = index; show_hire(), 20)
		row.alignment = HORIZONTAL_ALIGNMENT_LEFT
		var plain := _box(Color(0.1, 0.3, 0.16, 0.8) if index == looking else Color(0, 0, 0, 0), GREEN if index == looking else Color(0, 0, 0, 0))
		plain.set_content_margin_all(4)
		row.add_theme_stylebox_override("normal", plain)
		if not chosen.has(index):
			row.add_theme_color_override("font_color", DIM.lightened(0.3))
		names.add_child(row)

	# Whoever you're looking at, on the right
	var card := VBoxContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.add_theme_constant_override("separation", 4)
	body.add_child(card)
	var person: Dictionary = roster[looking]
	card.add_child(_label("%s  ·  %s" % [person.name, person.get("role", "")], 26))
	var about := _label(person.description, 18)
	about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	card.add_child(about)
	var stats := GridContainer.new()
	stats.columns = 2
	stats.add_theme_constant_override("h_separation", 24)
	card.add_child(stats)
	for stat in person.special.size():
		var value := int(person.special[stat])
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 2)
		var letter := _label("%s  %s" % [data.crew.specialLetters[stat], data.crew.specialNames[stat]], 16, DIM.lightened(0.3))
		letter.custom_minimum_size = Vector2(120, 0)
		line.add_child(letter)
		for pip in 10:                                   # ten pips, lit up to their score
			var block := ColorRect.new()
			block.color = GREEN if pip < value else Color(GREEN, 0.18)
			block.custom_minimum_size = Vector2(7, 12)
			block.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			line.add_child(block)
		line.add_child(_label("  %d" % value, 16))
		stats.add_child(line)

	var lineup := HBoxContainer.new()
	lineup.add_theme_constant_override("separation", 2)
	card.add_child(lineup)
	for index in range(1, roster.size()):
		var figure := _figure(index, 1.6)
		figure.modulate = Color(1, 1, 1, 1.0 if chosen.has(index) else 0.3)
		figure.mouse_filter = Control.MOUSE_FILTER_STOP
		figure.gui_input.connect(func(event): if event is InputEventMouseButton and event.pressed: looking = index; show_hire())
		lineup.add_child(figure)

	var actions := HBoxContainer.new()
	card.add_child(actions)
	var hired := chosen.has(looking)
	var toggle := _button("Let go" if hired else "Hire", func():
		if hired:
			chosen.erase(looking)
		elif chosen.size() < need:
			chosen.append(looking)
		show_hire(), 20)
	toggle.disabled = not hired and chosen.size() >= need
	actions.add_child(toggle)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	actions.add_child(gap)
	var done := _button("%s ›" % data.crew.hireDone, set_out, 20)
	done.disabled = chosen.size() != need
	actions.add_child(done)


## The crew is picked: out onto the road
func set_out() -> void:
	chosen.sort()
	var walkers: Array = [0]
	for index in chosen.slice(1):           # the first hand hired drives the wagon
		walkers.append(index)
	trail.set_walkers(walkers)
	game.new_journey(chosen)
	state = game.state
	show_town(0)


# ---- Towns and their stores -----------------------------------------------------------

func date_text() -> String:
	var month := int(data.rules.startMonth) - 1
	var day := int(data.rules.startDay) + int(state.day) - 1
	var year := int(data.rules.startYear)
	while day > MONTH_DAYS[month]:
		day -= MONTH_DAYS[month]
		month += 1
		if month > 11:
			month = 0
			year += 1
	return "%s %d, %d" % [MONTHS[month], day, year]


func show_town(index: int) -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	var place: Dictionary = data.trail.landmarks[index]
	var column := _panel(place.name, "%d caps" % state.caps)
	var last: bool = index == data.trail.landmarks.size() - 1
	if last:
		var words := _label("You made it to the end of the road in %d days. The rest of the journey's end is still to be built." % (int(state.day) - 1), 20)
		words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		column.add_child(words)
		return
	bought = {}
	save_journey()
	column.add_child(_button("Buy supplies", func(): show_store(index)))
	var leaving := _button("Hit the trail" if index == 0 else "Leave town", func():
		if int(state.brahmin) < 1:
			show_town(index)
			return
		set_off())
	column.add_child(leaving)
	if int(state.brahmin) < 1:
		column.add_child(_label(str(data.text.get("townNeedBrahmin", "You need at least one brahmin to pull the wagon.")), 18, DIM.lightened(0.3)))


func show_store(index: int) -> void:
	var place: Dictionary = data.trail.landmarks[index]
	var percent := float(place.get("supplies", 100))
	var column := _panel("Supplies", "%d caps" % state.caps)
	var rows := GridContainer.new()
	rows.columns = 5
	rows.add_theme_constant_override("h_separation", 18)
	rows.add_theme_constant_override("v_separation", 3)
	column.add_child(rows)
	for item in data.store.items:
		var price := int(round(float(item.price) * percent / 100.0))
		var stock: String = item.stock
		rows.add_child(_label(item.name, 20))
		rows.add_child(_label("%d %s" % [state[stock], item.unit], 20))
		rows.add_child(_label("%dc" % price, 20, DIM.lightened(0.3)))
		var less := _button("-", func():
			state[stock] -= int(item.bundle)
			state.caps += price
			bought[stock] = int(bought.get(stock, 0)) - 1
			show_store(index), 18, 2)
		less.disabled = int(bought.get(stock, 0)) < 1                 # only what was bought this visit goes back
		rows.add_child(less)
		var more := _button("+", func():
			state[stock] += int(item.bundle)
			state.caps -= price
			bought[stock] = int(bought.get(stock, 0)) + 1
			show_store(index), 18, 2)
		more.disabled = int(state.caps) < price
		rows.add_child(more)
	var done := _button("Done ›", func(): show_town(index), 20, 6)
	done.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(done)


# ---- The road -------------------------------------------------------------------------

func set_off() -> void:
	banner = ""
	pending = []
	_next()


func _hide_hud() -> void:
	if hud:
		hud.queue_free()
		hud = null
	trail.day_part = -1.0


func _show_hud() -> void:
	_hide_hud()
	hud = Control.new()
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.add_child(hud)
	var stop := Button.new()                        # the whole road is a button: tap to stop
	stop.flat = true
	stop.set_anchors_preset(Control.PRESET_FULL_RECT)
	stop.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	stop.pressed.connect(show_menu)
	hud.add_child(stop)
	var next: Dictionary = data.trail.landmarks[int(state.next)]
	var left := PanelContainer.new()
	left.add_theme_stylebox_override("panel", _box(Color(0.03, 0.05, 0.04, 0.82), Color(0.82, 0.72, 0.42)))
	left.position = Vector2(8, 8)
	var sky: String = game.todays_weather()
	left.add_child(_label("%s   Day %d%s\n%s, %d mi" % [date_text(), state.day, "   " + sky.capitalize() if sky != "" else "", next.name, int(next.mile) - int(state.miles)],
		18, Color(0.92, 0.86, 0.64)))
	hud.add_child(left)
	var right := PanelContainer.new()
	right.add_theme_stylebox_override("panel", _box(Color(0.03, 0.05, 0.04, 0.82), Color(0.82, 0.72, 0.42)))
	right.add_child(_label("Food %d   Water %d   Ammo %d   Caps %d" % [state.food, state.water, state.ammo, state.caps], 18, Color(0.92, 0.86, 0.64)))
	hud.add_child(right)
	right.position = Vector2(864 - 8 - right.get_combined_minimum_size().x, 8)
	var foot := PanelContainer.new()
	foot.add_theme_stylebox_override("panel", _box(Color(0.03, 0.05, 0.04, 0.82), Color(0.82, 0.72, 0.42)))
	var crew_line := "Crew %s   Wagon %d%%" % [game.health_word(), state.wagon]
	for index in game.members.size():
		var member: Dictionary = state.crew[index]
		var ills: Array = game.conditions(member)
		if not member.alive:
			crew_line += "   %s: dead" % game.members[index].name
		elif not ills.is_empty():
			crew_line += "   %s: %s" % [game.members[index].name, ", ".join(ills)]
	foot.add_child(_label(crew_line, 16, Color(0.92, 0.86, 0.64)))
	foot.position = Vector2(8, 400 - 8 - foot.get_combined_minimum_size().y)
	hud.add_child(foot)
	if banner != "":
		var news := PanelContainer.new()
		news.add_theme_stylebox_override("panel", _box(Color(0.03, 0.05, 0.04, 0.9), Color(0.96, 0.8, 0.4)))
		news.add_child(_label(banner, 18, Color(0.98, 0.9, 0.66)))
		news.position = Vector2(432 - news.get_combined_minimum_size().x / 2.0, 70)
		hud.add_child(news)


## A day is done: work out what happened, then show whatever needs showing, in order
func _end_day() -> void:
	var day: Dictionary = game.advance_day()
	banner = str(day.message)
	pending = []
	for death in game.take_deaths():
		pending.append(func(): show_page(str(data.crew.deathHeading), death.text))
	if day.event >= 0:
		pending.append(func(): show_event(day.event))
	if day.result == "arrived":
		pending.append(func(): show_town(game.landmarks.size() - 1))
	elif day.result != "traveling":
		pending.append(func(): show_end(day.result))
	elif day.landmark >= 0:
		pending.append(func(): show_arrival(day.landmark))
	_next()


## Shows the next thing waiting, or gets the caravan moving again
func _next() -> void:
	if not pending.is_empty():
		traveling = false
		trail.moving = false
		_hide_hud()
		var show: Callable = pending.pop_front()
		show.call()
		return
	if game.status() != "traveling":
		show_end(game.status())
		return
	var morning := game.start_day()
	if morning != "":
		banner = morning
	_clear()
	save_journey()
	traveling = true
	trail.moving = true
	day_clock = 0.0
	_show_hud()


## A page of words with a Continue button, and the lines of what changed under it
func show_page(heading: String, words: String, lines: Array = []) -> void:
	var column := _panel(heading)
	var body := _label(words, 19)
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(body)
	if not lines.is_empty():
		column.add_child(_label("   ".join(lines), 18, Color(0.98, 0.9, 0.5)))
	var on := _button("Continue ›", _next, 20, 6)
	on.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(on)


## Something happens on the road: the scene, and what you can do about it
func show_event(index: int) -> void:
	var begun: Dictionary = game.begin_event(index)
	if not begun.has_choices:
		_show_outcome(index, 0, begun)
		return
	var column := _panel(begun.title)
	var halves := HBoxContainer.new()
	halves.add_theme_constant_override("separation", 18)
	halves.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(halves)
	var scene := _label(begun.scene, 18)
	scene.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	scene.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scene.size_flags_vertical = Control.SIZE_EXPAND_FILL
	halves.add_child(scene)
	var options := VBoxContainer.new()
	options.custom_minimum_size = Vector2(330, 0)
	options.add_theme_constant_override("separation", 4)
	halves.add_child(options)
	options.add_child(_label(str(data.text.eventPrompt), 18, Color(0.98, 0.8, 0.4)))
	for place in begun.options.size():
		var option: Dictionary = begun.options[place]
		var button := _button(option.label, func(): _show_outcome(index, place, begun), 18, 5)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.disabled = not option.allowed
		options.add_child(button)
		if option.note != "":
			options.add_child(_label("    " + option.note, 14, DIM))


func _show_outcome(index: int, picked: int, begun: Dictionary) -> void:
	var outcome: Dictionary = game.choose(index, picked, begun)
	for death in game.take_deaths():
		pending.push_front(func(): show_page(str(data.crew.deathHeading), death.text))
	if outcome.fight != "":
		outcome.lines.append("(a fight would start here: not built yet)")
	show_page(begun.title, outcome.body, outcome.lines)


## The journey is over before the end of the road
func show_end(how: String) -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	var words: Variant = data.text.get("stranded" if how != "died" else "died", "The journey ends here.")
	if words is Dictionary:
		words = words.get(how, words.values()[0])
	if words is Array:
		words = "\n\n".join(words)
	var column := _panel("The journey ends")
	var body := _label(str(words), 19)
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(body)
	column.add_child(_button("Back to the title", func(): chosen = []; show_title(), 20, 6))


func show_arrival(index: int) -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	var place: Dictionary = data.trail.landmarks[index]
	var column := _panel(place.name)
	var words := _label(str(place.get("arrival", "")), 19)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(words)
	column.add_child(_button("Continue ›", func(): show_town(index), 20, 6))


func _process(delta: float) -> void:
	if not traveling:
		return
	day_clock += delta
	var length := float(data.rules.daySeconds)
	trail.day_part = clampf(day_clock / length, 0.0, 1.0)
	if day_clock >= length:
		day_clock = 0.0
		_end_day()


# ---- Keeping the journey ---------------------------------------------------------------

func save_journey() -> void:
	var file := FileAccess.open(SAVE, FileAccess.WRITE)
	if file:
		file.store_string(game.to_save())


func continue_journey() -> void:
	if not game.from_save(FileAccess.get_file_as_string(SAVE)):
		DirAccess.remove_absolute(SAVE)
		show_title()
		return
	state = game.state
	var walkers: Array = [0]
	for index in range(2, game.members.size()):
		walkers.append(game.members[index].art)
	trail.set_walkers(walkers)
	if game.status() != "traveling":
		show_end(game.status())
	elif game.at_town() >= 0:
		show_town(game.at_town())
	else:
		set_off()


# ---- Stopped on the road ---------------------------------------------------------------

func show_menu() -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	var column := _panel(date_text(), "Mile %d of %d" % [state.miles, game.trail_length()])
	var halves := HBoxContainer.new()
	halves.add_theme_constant_override("separation", 18)
	column.add_child(halves)
	var facts := GridContainer.new()
	facts.columns = 2
	facts.add_theme_constant_override("h_separation", 30)
	facts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	halves.add_child(facts)
	var next: Dictionary = game.landmarks[int(state.next)]
	for fact in [["Next stop", "%s, %d mi" % [next.name, game.miles_to_next()]], ["Food", "%d lb" % state.food], ["Water", "%d bottles" % state.water],
			["Crew health", game.health_word()], ["Wagon", "%d%%" % state.wagon], ["Pace", game.rules.paces[int(state.pace)].name],
			["Rations", game.rules.rations[int(state.rations)].name], ["Sky", game.todays_weather().capitalize() if game.todays_weather() != "" else "Clear"]]:
		facts.add_child(_label(fact[0], 17, DIM.lightened(0.3)))
		facts.add_child(_label(fact[1], 17))
	var options := VBoxContainer.new()
	options.custom_minimum_size = Vector2(330, 0)
	options.add_theme_constant_override("separation", 3)
	halves.add_child(options)
	var text: Dictionary = data.text
	for option in [[text.menuContinue, resume], [text.menuCrew, show_crew], [text.menuPaceRations, show_pace], [text.menuRest, rest_a_day]]:
		var button := _button(option[0], option[1], 18, 5)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		options.add_child(button)


## Back on the road, in the same day
func resume() -> void:
	_clear()
	traveling = true
	trail.moving = true
	_show_hud()


func rest_a_day() -> void:
	game.start_day()
	var day: Dictionary = game.advance_day(true)
	banner = str(day.message)
	pending = []
	for death in game.take_deaths():
		pending.append(func(): show_page(str(data.crew.deathHeading), death.text))
	pending.append(show_menu)
	_next()


func show_crew() -> void:
	var column := _panel("Crew", "Stimpaks %d   RadAway %d" % [state.stimpaks, state.radaway])
	column.add_theme_constant_override("separation", 3)
	for index in game.members.size():
		var member: Dictionary = state.crew[index]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		column.add_child(row)
		var figure := _figure(game.members[index].art, 0.6)
		figure.modulate = Color(1, 1, 1, 1.0 if member.alive else 0.3)
		row.add_child(figure)
		var name := _label(game.members[index].name, 18)
		name.custom_minimum_size = Vector2(110, 0)
		row.add_child(name)
		var bar := ProgressBar.new()
		bar.max_value = float(game.rules.maxHealth)
		bar.value = float(member.health)
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(200, 12)
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var fill := StyleBoxFlat.new()
		fill.bg_color = GREEN
		bar.add_theme_stylebox_override("fill", fill)
		var back := StyleBoxFlat.new()
		back.bg_color = Color(GREEN, 0.15)
		bar.add_theme_stylebox_override("background", back)
		row.add_child(bar)
		var ills: Array = game.conditions(member)
		var how := "Dead" if not member.alive else ", ".join(ills) if not ills.is_empty() else str(data.crew.healthy)
		var words := _label(how + ("   %d rads" % member.rads if int(member.rads) > 0 else ""), 16, DIM.lightened(0.3))
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(words)
		var stim := _button("Stimpak", func(): game.use_stimpak(index); show_crew(), 15, 2)
		stim.disabled = int(state.stimpaks) < 1 or not member.alive or int(member.health) >= int(game.rules.maxHealth)
		row.add_child(stim)
		var rad := _button("RadAway", func(): game.use_radaway(index); show_crew(), 15, 2)
		rad.disabled = int(state.radaway) < 1 or not member.alive or int(member.rads) < 1
		row.add_child(rad)
	var back_button := _button("Back", show_menu, 18, 5)
	back_button.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(back_button)


func show_pace() -> void:
	var pace: Dictionary = game.rules.paces[int(state.pace)]
	var column := _panel(str(data.text.menuPaceRations), "%d mi/day" % int(pace.miles))
	var halves := HBoxContainer.new()
	halves.add_theme_constant_override("separation", 14)
	column.add_child(halves)
	for side in [["pace", game.rules.paces], ["rations", game.rules.rations]]:
		var list := VBoxContainer.new()
		list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		list.add_theme_constant_override("separation", 3)
		halves.add_child(list)
		list.add_child(_label(str(side[0]).to_upper(), 16, DIM.lightened(0.3)))
		for place in side[1].size():
			var entry: Dictionary = side[1][place]
			var picked: bool = int(state[side[0]]) == place
			var button := _button(("> " if picked else "   ") + str(entry.name), func(): state[side[0]] = place; show_pace(), 18, 4)
			button.alignment = HORIZONTAL_ALIGNMENT_LEFT
			list.add_child(button)
			var about := _label(str(entry.description), 14, GREEN if picked else DIM.lightened(0.2))
			about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			list.add_child(about)
	var back_button := _button("Back", show_menu, 18, 5)
	back_button.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(back_button)
