extends Node
## Runs the game from the top: the title, hiring a crew, then the road.
## The road scene is always there behind the screens, as it is in the web version.

const GREEN := Color(0.36, 1.0, 0.54)
const DIM := Color(0.22, 0.6, 0.34)
const PANEL := Color(0.02, 0.09, 0.05, 0.94)
const GOLD := Color(0.92, 0.86, 0.64)
const BRASS := Color(0.82, 0.72, 0.42)
const TYPE := 1.28                # the terminal typeface is narrow, so it's set larger
const HUD_ICONS := ["gear", "food", "water", "ammo", "meds", "caps", "sun", "moon", "dust", "heat", "health", "rads", "rain", "radstorm"]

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
	for name in ["crew", "rules", "text", "trail", "store", "events", "market", "fights", "hunting", "map_route"]:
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
	label.add_theme_font_size_override("font_size", int(size * TYPE))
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
	button.add_theme_font_size_override("font_size", int(size * TYPE))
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
	var lines := TextureRect.new()                     # the lines of an old screen, across everything
	lines.texture = _scanlines()
	lines.stretch_mode = TextureRect.STRETCH_TILE
	lines.set_anchors_preset(Control.PRESET_FULL_RECT)
	lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lines.z_index = 5
	screen.add_child(lines)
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


var _lines: ImageTexture


func _scanlines() -> ImageTexture:
	if _lines == null:
		var image := Image.create(1, 4, false, Image.FORMAT_RGBA8)
		image.fill(Color(0, 0, 0, 0))
		image.set_pixel(0, 3, Color(0, 0, 0, 0.22))
		_lines = ImageTexture.create_from_image(image)
	return _lines


## A face from the portrait sheet (the dead are further down it)
func _portrait(art: int, size := 56.0, dead := false) -> TextureRect:
	var frame := AtlasTexture.new()
	frame.atlas = load("res://assets/portraits_hd.png")
	frame.region = Rect2(0, (art + (data.crew.roster.size() if dead else 0)) * 56, 56, 56)
	var picture := TextureRect.new()
	picture.texture = frame
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.custom_minimum_size = Vector2(size, size)
	picture.stretch_mode = TextureRect.STRETCH_SCALE
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return picture


## One of the small icons on the road display
func _icon(name: String, size := 22.0) -> TextureRect:
	var frame := AtlasTexture.new()
	frame.atlas = load("res://assets/hud_icons.png")
	frame.region = Rect2(0, HUD_ICONS.find(name) * 16, 16, 16)
	var picture := TextureRect.new()
	picture.texture = frame
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.custom_minimum_size = Vector2(size, size)
	picture.stretch_mode = TextureRect.STRETCH_SCALE
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return picture


func _plate() -> StyleBoxFlat:
	var box := _box(Color(0.05, 0.06, 0.05, 0.88), BRASS)
	box.set_corner_radius_all(4)
	box.set_content_margin_all(6)
	return box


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
	names.custom_minimum_size = Vector2(270, 0)
	names.add_theme_constant_override("separation", 1)
	body.add_child(names)
	for index in range(1, roster.size()):
		var mark := "[x] " if chosen.has(index) else "[  ] "
		var row := _button("%s%s   %s" % [mark, roster[index].name, roster[index].get("role", "")], func(): looking = index; show_hire(), 19, 3)
		row.alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var plain := _box(Color(0.1, 0.3, 0.16, 0.8) if index == looking else Color(0, 0, 0, 0), GREEN if index == looking else Color(0, 0, 0, 0))
		plain.set_content_margin_all(4)
		row.add_theme_stylebox_override("normal", plain)
		if not chosen.has(index):
			row.add_theme_color_override("font_color", DIM.lightened(0.3))
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 4)
		line.add_child(_portrait(index, 30))
		line.add_child(row)
		names.add_child(line)

	# Whoever you're looking at, on the right
	var card := VBoxContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.add_theme_constant_override("separation", 4)
	body.add_child(card)
	var person: Dictionary = roster[looking]
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	card.add_child(top)
	top.add_child(_portrait(looking, 72))
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(words)
	words.add_child(_label("%s  -  %s" % [person.name, person.get("role", "")], 24))
	var about := _label(person.description, 16)
	about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.add_child(about)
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
		var figure := _figure(index, 1.25)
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
	if index == data.trail.landmarks.size() - 1:
		show_ending()
		return
	bought = {}
	save_journey()
	column.add_theme_constant_override("separation", 3)
	var text: Dictionary = data.text
	var options := [[text.townSupplies, func(): show_store(index)], [text.townTrade, func(): show_trade(index)]]
	if index > 0:
		options.append(["%s  (%d%%)" % [text.townRepair, state.wagon], func(): show_notice(place.name, game.repair(), func(): show_town(index))])
		options.append(["%s  (%d caps)" % [text.townDoctor, game.doctor_cost()], func(): show_notice(place.name, game.doctor(), func(): show_town(index))])
	options.append([text.townMap, func(): show_map(func(): show_town(index))])
	options.append([text.townStart if index == 0 else text.townLeave, func():
		if int(state.brahmin) < 1:
			show_notice(place.name, str(text.townNeedBrahmin), func(): show_town(index))
		else:
			set_off()])
	for option in options:
		var button := _button(option[0], option[1], 19, 5)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		column.add_child(button)


## A few words and a button to go back
func show_notice(heading: String, words: String, back: Callable) -> void:
	var column := _panel(heading, "%d caps" % state.caps)
	var body := _label(words, 20)
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(body)
	var on := _button("Continue ›", back, 20, 6)
	on.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(on)


func show_trade(index: int, warning := "") -> void:
	var place: Dictionary = data.trail.landmarks[index]
	var column := _panel(str(data.text.tradeHeading), "%d caps   cargo %d/%d" % [state.caps, game.cargo_used(), game.cargo_room()])
	var rows := GridContainer.new()
	rows.columns = 6
	rows.add_theme_constant_override("h_separation", 18)
	rows.add_theme_constant_override("v_separation", 3)
	column.add_child(rows)
	for head in ["", "Have", "Buy", "Sell", "", ""]:
		rows.add_child(_label(head, 15, DIM.lightened(0.3)))
	for good in data.market.goods.size():
		var price := float(place.goods[good]) if good < place.goods.size() else 0.0
		rows.add_child(_label(data.market.goods[good].name, 19))
		rows.add_child(_label(str(int(state.goods[good])), 19))
		rows.add_child(_label(str(game.buy_price(price)) if price > 0 else "-", 19, DIM.lightened(0.3)))
		rows.add_child(_label(str(game.sell_price(price)) if price > 0 else "-", 19, DIM.lightened(0.3)))
		var sell := _button("Sell", func():
			state.goods[good] = int(state.goods[good]) - 1
			state.caps = int(state.caps) + game.sell_price(price)
			show_trade(index), 16, 2)
		sell.disabled = price <= 0 or int(state.goods[good]) < 1
		rows.add_child(sell)
		var buy := _button("Buy", func():
			if game.cargo_used() >= game.cargo_room():
				show_trade(index, str(data.text.tradeFull))
			elif int(state.caps) < game.buy_price(price):
				show_trade(index, str(data.text.townCantAfford))
			else:
				state.goods[good] = int(state.goods[good]) + 1
				state.caps = int(state.caps) - game.buy_price(price)
				show_trade(index), 16, 2)
		buy.disabled = price <= 0
		rows.add_child(buy)
	column.add_child(_label(warning, 16, Color(0.98, 0.8, 0.4)))
	var done := _button("Done ›", func(): show_town(index), 20, 6)
	done.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(done)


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
		var have := _label("%d %s" % [state[stock], item.unit], 20)
		have.custom_minimum_size = Vector2(96, 0)              # (so the buttons don't shift as the number grows)
		rows.add_child(have)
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
	var sky: String = game.todays_weather()
	var left := PanelContainer.new()
	left.add_theme_stylebox_override("panel", _plate())
	left.position = Vector2(6, 6)
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var date := HBoxContainer.new()
	date.add_theme_constant_override("separation", 8)
	left.add_child(date)
	date.add_child(_icon(sky if sky != "" else "sun", 28))
	var when := VBoxContainer.new()
	when.add_theme_constant_override("separation", -4)
	date.add_child(when)
	when.add_child(_label("%s   Day %d" % [date_text(), state.day], 16, GOLD))
	when.add_child(_label("%s %d mi  -  %s pace" % [next.name, int(next.mile) - int(state.miles), game.rules.paces[int(state.pace)].name], 13, BRASS))
	hud.add_child(left)

	var right := PanelContainer.new()
	right.add_theme_stylebox_override("panel", _plate())
	right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var stock := HBoxContainer.new()
	stock.add_theme_constant_override("separation", 6)
	right.add_child(stock)
	for item in [["food", state.food], ["water", state.water], ["ammo", state.ammo], ["meds", state.stimpaks], ["caps", state.caps]]:
		stock.add_child(_icon(item[0]))
		var count := _label(str(int(item[1])), 16, GOLD)
		count.custom_minimum_size = Vector2(34, 0)
		stock.add_child(count)
	hud.add_child(right)
	right.position = Vector2(864 - 6 - right.get_combined_minimum_size().x, 6)

	# A card for each of the crew along the bottom: face, name, health, and what ails them
	var cards := HBoxContainer.new()
	cards.add_theme_constant_override("separation", 4)
	cards.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for index in game.members.size():
		var member: Dictionary = state.crew[index]
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", _plate())
		card.custom_minimum_size = Vector2(166, 0)
		card.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var inside := HBoxContainer.new()
		inside.add_theme_constant_override("separation", 6)
		card.add_child(inside)
		inside.add_child(_portrait(game.members[index].art, 40, not member.alive))
		var words := VBoxContainer.new()
		words.add_theme_constant_override("separation", -2)
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		inside.add_child(words)
		words.add_child(_label(game.members[index].name, 13, GOLD))
		var health := ColorRect.new()
		health.color = Color(0.12, 0.14, 0.1)
		health.custom_minimum_size = Vector2(100, 6)
		var level := ColorRect.new()
		var part := float(member.health) / float(game.rules.maxHealth)
		level.color = Color(0.36, 0.86, 0.4) if part > 0.5 else Color(0.92, 0.76, 0.3) if part > 0.25 else Color(0.9, 0.36, 0.3)
		level.size = Vector2(100.0 * part, 6)
		health.add_child(level)
		words.add_child(health)
		var ills: Array = game.conditions(member)
		words.add_child(_label("Dead" if not member.alive else ills[0] if not ills.is_empty() else "OK", 11, BRASS if ills.is_empty() and member.alive else Color(0.96, 0.6, 0.4)))
		cards.add_child(card)
	hud.add_child(cards)
	cards.position = Vector2(432 - cards.get_combined_minimum_size().x / 2.0, 400 - 6 - cards.get_combined_minimum_size().y)
	var hint := _label("Tap to stop", 11, Color(GOLD, 0.7))
	hint.position = Vector2(864 - 86, 400 - 24 - cards.get_combined_minimum_size().y)
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(hint)
	if banner != "":
		var news := PanelContainer.new()
		news.add_theme_stylebox_override("panel", _plate())
		news.mouse_filter = Control.MOUSE_FILTER_IGNORE
		news.add_child(_label(banner, 16, Color(0.98, 0.9, 0.66)))
		news.position = Vector2(432 - news.get_combined_minimum_size().x / 2.0, 64)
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
	if outcome.fight != "" and data.fights.groups.has(outcome.fight):
		pending.push_front(func(): start_fight(outcome.fight))
	show_page(begun.title, outcome.body, outcome.lines)


## The journey is over before the end of the road
func show_end(how: String) -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	var words: Dictionary = data.text.get("died" if how == "died" else "stranded", {})
	DirAccess.remove_absolute(SAVE)
	var column := _panel(str(words.get("heading", "The journey ends")))
	var body := _label(str(words.get("body", "The journey ends here.")), 19)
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
	column.add_child(_button("Continue ›", func(): show_town(index) if place.town else show_sight(index), 20, 6))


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
	var choices := [[text.menuContinue, resume]]
	var sight := game.sight_ahead()
	if game.at_sight() >= 0:
		choices.append([str(text.menuExplore).replace("{name}", game.landmarks[game.at_sight()].name), func(): show_sight(game.at_sight())])
	elif sight >= 0:
		var stopping: bool = int(state.get("stop_at", -1)) == sight
		choices.append([("Don't stop at %s" if stopping else "Stop at %s") % game.landmarks[sight].name, func():
			state.stop_at = -1 if stopping else sight
			show_menu()])
	choices += [[text.menuCrew, show_crew], [text.menuPaceRations, show_pace], [data.hunting.menuLabel, start_hunt], [text.menuRest, rest_a_day],
		[text.menuMap, func(): show_map(show_menu)]]
	for option in choices:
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
		row.add_child(_portrait(game.members[index].art, 34, not member.alive))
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


# ---- Sights ----------------------------------------------------------------------------

func show_sight(index: int) -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	save_journey()
	var place: Dictionary = data.trail.landmarks[index]
	var name: String = place.name
	var column := _panel(name)
	var look := _button(str(data.text.menuExplore).replace("{name}", name), func():
		state.explored[name] = true
		pending = [func(): show_event(game.pick_event(name, "explore")), func(): show_sight(index)]
		_next(), 19, 5)
	look.disabled = state.explored.has(name) or game.pick_event(name, "explore") < 0
	column.add_child(look)
	var camp := _button(str(data.text.menuRestAt).replace("{name}", name), func():
		state.camped[name] = true
		var event := game.pick_event(name, "camp")
		game.start_day()
		game.advance_day(true)
		pending = []
		for death in game.take_deaths():
			pending.append(func(): show_page(str(data.crew.deathHeading), death.text))
		if event >= 0:
			pending.append(func(): show_event(event))
		pending.append(func(): show_sight(index))
		_next(), 19, 5)
	camp.disabled = state.camped.has(name)
	column.add_child(camp)
	column.add_child(_button(str(data.text.townLeave), set_off, 19, 5))


# ---- The map ---------------------------------------------------------------------------

func show_map(back: Callable) -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	var column := _panel("The road", "Mile %d of %d" % [state.miles, game.trail_length()])
	var amber := Color(0.98, 0.76, 0.36)
	var chart := Control.new()
	chart.size_flags_vertical = Control.SIZE_EXPAND_FILL
	chart.custom_minimum_size = Vector2(0, 240)
	column.add_child(chart)
	var road: Array = data.map_route.map.road
	var wide := float(data.map_route.map.width)
	var tall := float(data.map_route.map.height)
	var fit := func(point: Array) -> Vector2: return Vector2(float(point[0]) / wide * 800.0 + 10.0, float(point[1]) / tall * 230.0 + 4.0)
	var line := Line2D.new()
	line.width = 3.0
	line.default_color = Color(amber, 0.55)
	for point in road:
		line.add_point(fit.call(point))
	chart.add_child(line)
	# Each stop sits along the road by its mileage, and so does the caravan
	var length := float(game.trail_length())
	for index in game.landmarks.size():
		var place: Dictionary = game.landmarks[index]
		var at: Vector2 = fit.call(road[int(float(place.mile) / length * (road.size() - 1))])
		var dot := ColorRect.new()
		dot.color = amber if place.town else Color(amber, 0.6)
		dot.size = Vector2(9, 9) if place.town else Vector2(6, 6)
		dot.position = at - dot.size / 2.0
		chart.add_child(dot)
		var name := _label(place.name, 13, amber if int(place.mile) <= int(state.miles) else Color(amber, 0.6))
		name.position = at + Vector2(-20, 8 if index % 2 == 0 else -24)
		chart.add_child(name)
	var here: Vector2 = fit.call(road[int(float(state.miles) / length * (road.size() - 1))])
	var marker := ColorRect.new()
	marker.color = GREEN
	marker.size = Vector2(11, 11)
	marker.position = here - marker.size / 2.0
	marker.rotation = PI / 4.0
	marker.pivot_offset = marker.size / 2.0
	chart.add_child(marker)
	var close := _button("Back", back, 18, 5)
	close.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(close)


# ---- Fights and hunting ----------------------------------------------------------------

func start_fight(name: String) -> void:
	_clear()
	_hide_hud()
	trail.moving = false
	traveling = false                    # (the day waits while this plays out)
	var fight := Shoot.new()
	ui.add_child(fight)
	fight.start_fight(game, name)
	fight.done.connect(func(result: Dictionary):
		var group: Dictionary = data.fights.groups[name]
		var how: Dictionary = group.won if result.won else group.lost
		var words: String = str(data.fights.ranText) if result.ran else str(how.text)
		var lines: Array = game.apply_named(how.effects)
		for death in game.take_deaths():
			pending.push_front(func(): show_page(str(data.crew.deathHeading), death.text))
		show_page(str(data.fights.wonHeading if result.won else data.fights.lostHeading), words, lines))


func start_hunt() -> void:
	if int(state.ammo) < 1:
		show_notice(str(data.hunting.heading), str(data.hunting.noAmmo), show_menu)
		return
	_clear()
	_hide_hud()
	trail.moving = false
	traveling = false                    # (the day waits while this plays out)
	var hunt := Shoot.new()
	ui.add_child(hunt)
	hunt.start_hunt(game)
	hunt.done.connect(func(result: Dictionary):
		var kept := mini(int(result.meat), int(data.hunting.carryLimit))
		state.food = int(state.food) + kept
		var words: String = str(data.hunting.nothing)
		if kept > 0:
			var list := []
			for animal in result.bagged:
				list.append("%d %s" % [result.bagged[animal], animal])
			words = str(data.hunting.bagged).replace("{list}", ", ".join(list)) + "\n\n" + str(data.hunting.broughtBack).replace("{n}", str(kept))
		# A hunt takes the rest of the day
		game.start_day()
		game.advance_day(true)
		pending = []
		for death in game.take_deaths():
			pending.append(func(): show_page(str(data.crew.deathHeading), death.text))
		pending.append(show_menu)
		show_page(str(data.hunting.heading), words, ["Food +%d" % kept] if kept > 0 else []))


# ---- The end of the road ---------------------------------------------------------------

func show_ending() -> void:
	traveling = false
	trail.moving = false
	_hide_hud()
	DirAccess.remove_absolute(SAVE)
	pending = []
	for page in game.epilogues():
		pending.append(func(): show_page(str(page.heading), str(page.text)))
	pending.append(show_score)
	var last: Dictionary = game.landmarks[-1]
	show_page(str(last.name), str(last.get("arrival", "")))


func show_score() -> void:
	var column := _panel(str(data.text.scoreHeading), "%d days" % (int(state.day) - 1))
	var rows := GridContainer.new()
	rows.columns = 2
	rows.add_theme_constant_override("h_separation", 60)
	column.add_child(rows)
	var tally: Array = game.score()
	for index in tally.size():
		var final: bool = index == tally.size() - 1
		rows.add_child(_label(str(tally[index][0]), 22 if final else 17, GREEN if final else DIM.lightened(0.3)))
		rows.add_child(_label(str(tally[index][1]), 22 if final else 17))
	var again := _button("Back to the title", func(): chosen = []; show_title(), 18, 5)
	again.size_flags_horizontal = Control.SIZE_SHRINK_END
	column.add_child(again)


## For testing from a keyboard: F8 starts a fight, F9 jumps to the end of the road
func _unhandled_key_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed) or state.is_empty():
		return
	if event.keycode == KEY_F8:
		pending = []
		start_fight("raiders")
	elif event.keycode == KEY_F9:
		state.miles = game.trail_length()
		state.next = game.landmarks.size() - 1
		show_ending()
