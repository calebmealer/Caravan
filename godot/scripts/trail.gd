extends Node2D
## The caravan on the road: scenery sliding past at different speeds, the crew walking,
## the day turning to night, and the wagon's lantern lighting what's near it.
##
## Everything is measured as in the web version (a 432 x 200 picture) and drawn at double
## size, since the sprites are drawn with pixels half that big.

const SCALE := 2.0
const LAYERS := [            # picture, how fast it slides (pixels a second), how far away (0 near, 1 far)
	["bg_ridge", 3.0, 1.0], ["bg_far_california", 9.0, 0.72], ["bg_mid_california", 21.0, 0.38],
	["bg_near_california", 66.0, 0.0],
]
const FRONT_SPEED := 114.0
const WAGON := Vector2(136, 118)
const ANIMALS := [Vector2(222, 120), Vector2(204, 124), Vector2(240, 124)]
const CREW_X := [120, 300, 102, 84]        # walkers; the driver rides
const CREW_Y := 136
const DAY_SECONDS := 40.0                  # a whole day and night, for now
const NEAR_LIGHT := 2                      # things lamps and fires can light
const FAR_LIGHT := 1                       # things too far off for that

var layers: Array[Sprite2D] = []
var front: Sprite2D
var walkers: Array[Sprite2D] = []
var animals: Array[Sprite2D] = []
var loads: Array[Sprite2D] = []
var wagon: Sprite2D
var sky: TextureRect
var sky_gradient := Gradient.new()
var dusk: CanvasModulate
var lantern: PointLight2D
var clock := 0.0
var moving := true                         # false while the caravan is stopped in a town
var day_part := -1.0                       # how far through the day it is (0 dawn to 1 night), or -1 to let it run by itself
var who: Array = [0, 1, 3, 4]              # which crew walk (their place in crew_hd.png)


func _ready() -> void:
	sky = TextureRect.new()
	var sky_texture := GradientTexture2D.new()
	sky_texture.gradient = sky_gradient
	sky_texture.fill_from = Vector2(0, 0)
	sky_texture.fill_to = Vector2(0, 1)
	sky.texture = sky_texture
	sky.size = Vector2(864, 250)
	sky.stretch_mode = TextureRect.STRETCH_SCALE
	sky.z_index = -100
	add_child(sky)

	for entry in LAYERS:
		var strip := _strip(entry[0])
		# Only the road and what's on it are near enough for the lantern to reach
		strip.light_mask = NEAR_LIGHT if entry[2] == 0.0 else FAR_LIGHT
		layers.append(strip)
	wagon = _sprite("wagon_hd", Vector2(144, 80), WAGON)
	for index in ANIMALS.size():
		animals.append(_sprite("brahmin_hd", Vector2(80, 64), ANIMALS[index]))
		loads.append(_sprite("brahmin_loads_hd", Vector2(80, 64), ANIMALS[index]))
	for index in CREW_X.size():
		walkers.append(_sprite("crew_hd", Vector2(32, 64), Vector2(CREW_X[index] - 8, CREW_Y)))
	front = _strip("bg_front")
	front.light_mask = NEAR_LIGHT

	# Night falls by tinting everything; lights then cut through the tint
	dusk = CanvasModulate.new()
	add_child(dusk)
	lantern = PointLight2D.new()
	var glow := GradientTexture2D.new()
	glow.gradient = Gradient.new()
	glow.gradient.set_color(0, Color(1, 1, 1, 1))
	glow.gradient.set_color(1, Color(1, 1, 1, 0))
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(1.0, 0.5)
	glow.width = 256
	glow.height = 256
	lantern.texture = glow
	lantern.color = Color(1.0, 0.72, 0.38)
	lantern.texture_scale = 1.6
	lantern.position = (WAGON + Vector2(63, 10)) * SCALE
	lantern.range_item_cull_mask = NEAR_LIGHT
	add_child(lantern)


## A strip of scenery that repeats sideways, drawn across the whole picture
func _strip(picture: String) -> Sprite2D:
	var strip := Sprite2D.new()
	strip.texture = load("res://assets/%s.png" % picture)
	strip.centered = false
	strip.scale = Vector2(SCALE, SCALE)
	strip.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	strip.region_enabled = true
	strip.region_rect = Rect2(0, 0, 432, 200)
	add_child(strip)
	return strip


## One frame of a sheet whose frames run down the picture; `at` is in web-version pixels
func _sprite(picture: String, frame: Vector2, at: Vector2) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.texture = load("res://assets/%s.png" % picture)
	sprite.centered = false
	sprite.region_enabled = true
	sprite.region_rect = Rect2(Vector2.ZERO, frame)
	sprite.position = at * SCALE
	sprite.set_meta("frame", frame)
	sprite.light_mask = NEAR_LIGHT
	add_child(sprite)
	return sprite


func _frame(sprite: Sprite2D, index: int) -> void:
	var frame: Vector2 = sprite.get_meta("frame")
	sprite.region_rect = Rect2(Vector2(0, frame.y * index), frame)


func _process(delta: float) -> void:
	clock += delta
	var pace := 1.0 if moving else 0.0
	for index in layers.size():
		layers[index].region_rect.position.x += LAYERS[index][1] * delta * pace
	front.region_rect.position.x += FRONT_SPEED * delta * pace

	var step := int(clock * 8.0)
	if not moving:
		step = 0
	_frame(wagon, step % 4)
	for index in animals.size():
		var pose := (step / 2 + index) % 4 if moving else 5
		_frame(animals[index], index * 8 + pose)
		_frame(loads[index], index * 8 + pose)
	for index in walkers.size():
		_frame(walkers[index], who[index] * 11 + ((step + index * 3) % 8 if moving else 8))

	# The day: 0 dawn, 0.25 noon, 0.5 dusk, 0.75 midnight
	var day := fmod(clock / DAY_SECONDS + 0.2, 1.0) if day_part < 0.0 else 0.04 + day_part * 0.62
	var night := clampf((sin((day - 0.5) * TAU) + 0.25) * 1.4, 0.0, 1.0)             # 0 by day, 1 in the dark
	var low := clampf(1.0 - absf(sin(day * TAU)) * 2.2, 0.0, 1.0) * (1.0 - night)    # the sun near the horizon
	var tint := Color(1, 1, 1).lerp(Color(1.0, 0.72, 0.56), low).lerp(Color(0.2, 0.24, 0.46), night)
	dusk.color = tint
	sky_gradient.set_color(0, Color(0.36, 0.56, 0.86).lerp(Color(0.42, 0.3, 0.52), low).lerp(Color(0.03, 0.04, 0.12), night))
	sky_gradient.set_color(1, Color(0.74, 0.84, 0.94).lerp(Color(0.98, 0.66, 0.42), low).lerp(Color(0.1, 0.11, 0.26), night))
	# (the sky is its own light: it isn't dimmed with the land)
	sky.modulate = Color(1.0 / maxf(tint.r, 0.05), 1.0 / maxf(tint.g, 0.05), 1.0 / maxf(tint.b, 0.05))
	lantern.energy = night * 1.5 * (0.92 + 0.08 * sin(clock * 11.0))
	# Far-off land fades toward the color of the sky behind it
	var air: Color = sky_gradient.get_color(1)
	for index in layers.size():
		var depth: float = LAYERS[index][2]
		var hazed := Color(1, 1, 1).lerp(Color(air.r / maxf(tint.r, 0.05), air.g / maxf(tint.g, 0.05), air.b / maxf(tint.b, 0.05)), depth * 0.55)
		layers[index].modulate = hazed


## Who walks beside the wagon: you, then the hands that aren't driving
func set_walkers(crew: Array) -> void:
	who = crew
