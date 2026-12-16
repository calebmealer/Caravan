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


func _ready() -> void:
	for name in ["crew", "rules", "text", "trail"]:
		data[name] = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % name))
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


func _button(text: String, pressed: Callable, size := 22) -> Button:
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
	var start := _button("New journey", show_hire, 26)
	column.add_child(start)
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
		var figure := _figure(index, 1.5)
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
	_clear()
