extends RefCounted
class_name Game
## The rules of the journey, with nothing about how it looks: the caravan's state, the crew's
## health, the weather, a day's travel, and the events of the road. It follows the web
## version's rules (web/js/caravan.js, crew.js and events.js) and reads the same data.

const SPECIAL := ["strength", "perception", "endurance", "charisma", "intelligence", "agility", "luck"]
const SUPPLIES := ["caps", "food", "water", "ammo", "stimpaks", "radaway", "brahmin", "parts", "wagon"]
const CONDITIONS := ["injured", "sick", "addicted"]
const ENDURANCE := 2

var data: Dictionary                 # everything in godot/data/
var state: Dictionary                # the journey so far (this is what a save holds)
var members: Array = []              # you and the hands you hired, from the roster, each with "art"
var rules: Dictionary
var landmarks: Array
var events: Array


func _init(game_data: Dictionary) -> void:
	data = game_data
	rules = data.rules
	landmarks = data.trail.landmarks
	events = data.events


static func named(text: String, name: String) -> String:
	return text.replace("{name}", name)


static func rand(below: int) -> int:
	return randi() % maxi(below, 1)


static func chance(percent: float) -> bool:
	return randf() * 100.0 < percent


# ---- Starting out ---------------------------------------------------------------------

## `hired`: places in the roster of the four hands, the driver first
func new_journey(hired: Array) -> void:
	members = []
	for index in [0] + hired:
		var person: Dictionary = data.crew.roster[index].duplicate(true)
		person["art"] = index
		members.append(person)
	var crew := []
	for person in members:
		crew.append({alive = true, just_died = false, health = int(rules.maxHealth), rads = 0, injured = false, sick = false,
			dehydrated = false, addicted = false, rad_warned = false, cause = "exhaustion"})
	state = {
		hired = members.map(func(person): return person.name), day = 1, miles = 0, next = 1, crew = crew,
		caps = int(rules.startingCaps), food = 0, water = 0, ammo = 0, stimpaks = 0, radaway = 0, brahmin = 0, parts = 0, wagon = 100,
		pace = int(rules.defaultPace), rations = int(rules.defaultRations), wild = false,
		memories = {}, seen = {}, gap = {}, story_day = -99, weather = "", weather_day = 0, yesterday = "",
		goods = data.market.goods.map(func(_good): return 0), stop_at = -1, explored = {}, camped = {},
	}


# ---- The crew -------------------------------------------------------------------------

func living() -> int:
	return state.crew.filter(func(member): return member.alive).size()


func average_health() -> int:
	var alive: Array = state.crew.filter(func(member): return member.alive)
	if alive.is_empty():
		return 0
	var total := 0
	for member in alive:
		total += int(member.health)
	return total / alive.size()


func health_level(health: int) -> int:
	if health >= int(rules.healthGood):
		return 0
	if health >= int(rules.healthFair):
		return 1
	if health >= int(rules.healthPoor):
		return 2
	return 3


func health_word() -> String:
	return data.text.healthWords[health_level(average_health())]


## Whoever alive is best at a S.P.E.C.I.A.L. stat (you, if it's a tie)
func best_at(stat: int) -> int:
	var best := -1
	for index in range(members.size() - 1, -1, -1):
		if state.crew[index].alive and (best < 0 or int(members[index].special[stat]) > int(members[best].special[stat])):
			best = index
	return maxi(best, 0)


func pick_victim() -> int:
	var hands := []
	for index in range(1, members.size()):
		if state.crew[index].alive:
			hands.append(index)
	return hands[rand(hands.size())] if hands.size() else 0


func change_health(member: Dictionary, amount: int, cause: String) -> void:
	if not member.alive:
		return
	member.health = clampi(int(member.health) + amount, 0, int(rules.maxHealth))
	if member.health == 0:
		member.alive = false
		member.just_died = true
		member.cause = cause


func add_rads(member: Dictionary, amount: int, index := -1) -> void:
	if not member.alive:
		return
	var resist := float(members[index].get("radResist", 0)) if amount > 0 and index >= 0 else 0.0
	member.rads = maxi(int(member.rads) + int(round(amount * (1.0 - resist))), 0)
	if member.rads >= int(rules.radsFatal):
		change_health(member, -int(member.health), "radiation")


func _rads_cost(rads: int) -> int:
	if rads >= int(rules.radsCritical):
		return int(rules.radsCriticalCost)
	if rads >= int(rules.radsSevere):
		return int(rules.radsSevereCost)
	if rads >= int(rules.radsMild):
		return int(rules.radsMildCost)
	return 0


func conditions(member: Dictionary) -> Array:
	var names: Dictionary = data.crew.conditionNames
	var list := []
	if member.sick:
		list.append(names.sick)
	if member.dehydrated:
		list.append(names.dehydrated)
	if int(member.rads) >= int(rules.radsMild):
		list.append(names.radSick)
	if member.injured:
		list.append(names.injured)
	if member.addicted:
		list.append(names.addicted)
	return list


## A day's toll on everyone. Returns a message if someone fell sick, or ""
func daily_health(resting: bool, starving: bool, parched: bool) -> String:
	var pace: Dictionary = rules.paces[int(state.pace)]
	var ration: Dictionary = rules.rations[int(state.rations)]
	var message := ""
	for index in state.crew.size():
		var member: Dictionary = state.crew[index]
		if not member.alive:
			continue
		var costs := []                                # [amount, why], the biggest names the cause of death
		costs.append([int(ration.healthCost) + (0 if resting else int(pace.healthCost)), "exhaustion"])
		if starving:
			costs.append([int(rules.starvingCost), "starvation"])
		member.dehydrated = parched
		if parched:
			costs.append([int(rules.dehydrationCost), "thirst"])
		if member.injured:
			costs.append([int(rules.injuryCost), "wounds"])
			member.injured = not chance(rules.injuryRecoverResting if resting else rules.injuryRecover)
		if member.sick:
			costs.append([int(rules.sicknessCost), "sickness"])
			member.sick = not chance(rules.sicknessRecoverResting if resting else rules.sicknessRecover)
		else:
			var endurance := int(members[index].special[ENDURANCE])
			var odds := float(rules.sicknessChance) - (endurance - float(rules.specialAverage)) * float(rules.enduranceSicknessBonus)
			if int(state.rations) == rules.rations.size() - 1:
				odds += float(rules.sicknessChanceBareBones)
			if not resting and int(state.pace) == rules.paces.size() - 1:
				odds += float(rules.sicknessChanceGrueling)
			if parched:
				odds += float(rules.sicknessChanceDehydrated)
			if rand(1000) < odds:
				member.sick = true
				if message == "":
					message = named(data.crew.fellSick, members[index].name)
		if member.addicted:
			costs.append([int(rules.addictionCost), "withdrawal"])
			member.addicted = not chance(rules.addictionRecoverResting if resting else rules.addictionRecover)
		costs.append([_rads_cost(int(member.rads)), "radiation"])
		if int(member.rads) >= int(rules.radsMild) and not member.rad_warned:
			member.rad_warned = true
			if message == "":
				message = named(data.crew.gotRadSick, members[index].name)
		var total := 0
		var worst := ["", 0]
		for cost in costs:
			total += cost[0]
			if cost[0] > worst[1]:
				worst = [cost[1], cost[0]]
		var recovery := int(rules.restRecovery if resting else rules.dailyRecovery)
		change_health(member, recovery - total, worst[0] if worst[0] != "" else "exhaustion")
	return message


## The pages announcing who has died since the last call (your own death is the ending's)
func take_deaths() -> Array:
	var pages := []
	for index in state.crew.size():
		var member: Dictionary = state.crew[index]
		if not member.just_died:
			continue
		member.just_died = false
		if index == 0:
			continue
		var name: String = members[index].name
		var words: String = data.crew.deaths.get(member.cause, data.crew.deaths.exhaustion)
		var burial: String = data.crew.burials[rand(data.crew.burials.size())]
		pages.append({index = index, text = named(words, name) + "\n\n" + named(burial, name)})
	return pages


# ---- The road -------------------------------------------------------------------------

func trail_length() -> int:
	return int(landmarks[-1].mile)


func is_sight(index: int) -> bool:
	return index > 0 and index < landmarks.size() - 1 and not landmarks[index].town


func next_town() -> int:
	var index := int(state.next)
	while is_sight(index):
		index += 1
	return index


func miles_to_next() -> int:
	return int(landmarks[int(state.next)].mile) - int(state.miles)


func todays_weather() -> String:
	return state.weather if int(state.weather_day) == int(state.day) else ""


func _roll_weather() -> String:
	var mojave := int(state.miles) >= int(rules.mojaveMile)
	if chance(rules.dustChanceMojave if mojave else rules.dustChanceCalifornia):
		return "dust"
	if chance(rules.rainChanceMojave if mojave else rules.rainChanceCalifornia):
		return "rain"
	if mojave and chance(rules.radstormChanceMojave):
		return "radstorm"
	if mojave and chance(rules.heatChanceMojave):
		return "heat"
	return ""


## The morning: what the sky is doing today. Returns a message about it, or ""
func start_day() -> String:
	if int(state.weather_day) == int(state.day):
		return ""
	state.yesterday = state.weather if int(state.weather_day) == int(state.day) - 1 else ""
	state.weather_day = state.day
	state.weather = _roll_weather()
	var text: Dictionary = data.text
	match state.weather:
		"rain":
			var water := living() * int(rules.rainWater)
			state.water += water
			return str(text.weatherRain).replace("{n}", str(water))
		"radstorm":
			var rads := randi_range(int(rules.radstormRads[0]), int(rules.radstormRads[1]))
			for index in state.crew.size():
				add_rads(state.crew[index], rads, index)
			return str(text.weatherRadstorm).replace("{n}", str(rads))
		"dust":
			return text.weatherDust
		"heat":
			return text.weatherHeat
	return ""


func daily_miles() -> int:
	var speed := float(rules.brahminSpeedPercent[mini(int(state.brahmin), 3)])
	var weather := float(rules.weatherMiles.get(todays_weather(), 100))
	var miles := int(floor(float(rules.paces[int(state.pace)].miles) * speed / 100.0 * weather / 100.0))
	if miles > 0:
		miles += randi_range(-int(rules.dailyMilesWobble), int(rules.dailyMilesWobble))
	return maxi(miles, 0)


func fix_wagon() -> bool:
	if int(state.wagon) > 0:
		return false
	state.wagon = 0
	if int(state.parts) == 0:
		return false
	state.parts -= 1
	state.wagon = 100
	return true


## Whether the journey can go on: "traveling", or how it ended
func status() -> String:
	if not state.crew[0].alive or living() == 0:
		return "died"
	if int(state.wagon) <= 0:
		return "stranded"
	if int(state.brahmin) <= 0:
		return "noBrahmin"
	return "traveling"


## One day, on the road or resting. Returns what happened:
## { message, stop, landmark (reached, or -1), passed [sights gone by], event (or -1), result }
func advance_day(resting := false) -> Dictionary:
	var result := {message = "", stop = false, landmark = -1, passed = [], event = -1, result = "traveling", death = false}
	var text: Dictionary = data.text
	var pace: Dictionary = rules.paces[int(state.pace)]
	var ration: Dictionary = rules.rations[int(state.rations)]
	var old_level := health_level(average_health())
	var mouths := living()
	var food_needed := mouths * int(ration.food)
	var thirst := int(rules.heatThirst) if todays_weather() == "heat" else 0
	var water_needed := mouths * ((1 if resting else int(pace.water)) + thirst)
	var starving := int(state.food) < food_needed
	var parched := int(state.water) < water_needed
	var food_ran_out := starving and int(state.food) > 0
	var water_ran_out := parched and int(state.water) > 0
	state.food = maxi(int(state.food) - food_needed, 0)
	state.water = maxi(int(state.water) - water_needed, 0)
	if resting:
		result.message = text.msgRested

	var sickness := daily_health(resting, starving, parched)
	if health_level(average_health()) > old_level:
		result.message = text.msgWeaker
		result.stop = true
	if starving:
		result.message = text.msgNoFood
		result.stop = result.stop or food_ran_out
	if parched:
		result.message = text.msgNoWater
		result.stop = result.stop or water_ran_out
	if sickness != "":
		result.message = sickness
		result.stop = true
	if state.crew.any(func(member): return member.just_died):
		result.death = true
		result.stop = true

	if not resting:
		state.wagon = int(state.wagon) - int(pace.wagonWear)
		if fix_wagon():
			result.message = text.msgWagonFixed
			result.stop = true

	if not resting and status() == "traveling":
		var stop_at := int(state.get("stop_at", -1))
		var stopping := is_sight(stop_at) and stop_at >= int(state.next) and int(landmarks[stop_at].mile) > int(state.miles)
		var miles := mini(daily_miles(), int(landmarks[stop_at if stopping else next_town()].mile) - int(state.miles))
		state.miles = int(state.miles) + miles
		while is_sight(int(state.next)) and int(landmarks[int(state.next)].mile) <= int(state.miles) and not (stopping and int(state.next) == stop_at):
			result.passed.append(int(state.next))
			state.next = int(state.next) + 1
		if miles_to_next() == 0:
			result.landmark = int(state.next)
			result.stop = true
			state.stop_at = -1
			if int(state.next) == landmarks.size() - 1:
				result.result = "arrived"
			else:
				state.next = int(state.next) + 1

	if result.result != "arrived":
		result.result = status()
	if result.result != "traveling":
		result.stop = true

	# What the road brings: a part of someone's story, a follow-up that's owed, or an event
	var calm: bool = not resting and (not result.stop or (result.landmark >= 0 and result.result == "traveling" and not result.death))
	var turn: bool = int(state.day) - int(state.story_day) >= int(rules.storyGapDays) and chance(rules.storyChance)
	var due := calm and pick_event("", "", "due") >= 0
	if calm and (due or turn):
		result.event = pick_event("", "", "due" if due else "story")
		if result.event >= 0:
			result.stop = true
			state.story_day = state.day
	var owed := pick_event("", "", "owed") if calm and result.event < 0 else -1
	if owed >= 0:
		result.event = owed
		result.stop = true
	elif not resting and not result.stop and chance(rules.eventChance):
		result.event = pick_event()
		result.stop = result.event >= 0

	state.day = int(state.day) + 1
	return result


# ---- Events ---------------------------------------------------------------------------

func amount_of(stat: String) -> int:
	var special := SPECIAL.find(stat)
	if special >= 0:
		return int(members[best_at(special)].special[special])
	return int(state[stat]) if SUPPLIES.has(stat) else 0


func has_needs(needs: Array) -> bool:
	return needs.all(func(need): return amount_of(need.stat) >= int(need.value))


## "You need 20 rounds of ammo and 60 caps", or "Nobody has Charisma 7"
func needs_text(needs: Array) -> String:
	for need in needs:
		if SPECIAL.has(need.stat):
			return str(data.text.needsSpecial).replace("{stat}", str(need.stat).capitalize()).replace("{n}", str(int(need.value)))
	var parts := []
	for need in needs:
		var names: Array = data.text.needNames.get(need.stat, [need.stat, need.stat])
		parts.append("%d %s" % [int(need.value), names[0] if int(need.value) == 1 else names[1]])
	return str(data.text.needsPrefix) + " and ".join(parts)


func _has_person(name: String) -> bool:
	for index in members.size():
		if members[index].name == name:
			return state.crew[index].alive
	return false


## An event that can happen right now, or -1. sight and stay pick a sight's own events.
## story: "" the road's events; "story" the crew's own; "due" a story part about to run out
## of road; "owed" a follow-up about to run out of road.
func pick_event(sight := "", stay := "", story := "") -> int:
	var weights := []
	var total := 0.0
	var weather := todays_weather() if todays_weather() != "" else "clear"
	for event in events:
		var weight := 0.0
		var event_sight: String = event.sight if event.sight != null else ""
		var event_stay: String = event.stay if event.stay != null else ""
		var about: String = event.crew if event.crew != null else ""
		var left := float(event.maxMile) - float(state.miles)
		var ok: bool = event_sight == sight and event_stay == stay
		if (story == "story" or story == "due") and about == "":
			ok = false
		if story == "owed" and (about != "" or event.after.is_empty() or left > float(rules.followUpUrgentMiles)):
			ok = false
		if story == "" and sight == "" and about != "":
			ok = false
		if story == "due" and left > float(rules.storyUrgentMiles):
			ok = false
		var key: String = str(event.title).to_lower()
		if ok:
			ok = (sight != "" or (float(state.miles) >= float(event.minMile) and float(state.miles) <= float(event.maxMile))) \
				and (event.weather.is_empty() or event.weather.has(weather)) \
				and not (event.once and state.seen.has(key)) and int(state.gap.get(key, 0)) <= 0 \
				and (not event.wild or state.wild) and has_needs(event.needs)
		if ok:
			for person in [about] + event["with"]:
				if person != "" and not _has_person(person):
					ok = false
			for memory in event.after:
				ok = ok and state.memories.has(memory)
			for memory in event.unless:
				ok = ok and not state.memories.has(memory)
		if ok:
			var closing := 1.0 + 60.0 / maxf(left, 4.0) if story != "" else 1.0
			var local := float(rules.localEventBoost) if story == "" and sight == "" and float(event.maxMile) - float(event.minMile) <= float(rules.localEventMiles) else 1.0
			weight = float(event.weight) * closing * local * (float(rules.followUpBoost) if not event.after.is_empty() else 1.0) \
				* (float(rules.weatherEventBoost) if not event.weather.is_empty() else 1.0)
		weights.append(weight)
		total += weight
	if total <= 0.0:
		return -1
	var roll := randf() * total
	for index in weights.size():
		if roll < weights[index]:
			return index
		roll -= weights[index]
	return -1


## Starts an event: marks it seen and says what to show.
## Returns { title, scene, has_choices, options [{ label, allowed, note }], victim }
func begin_event(index: int) -> Dictionary:
	var event: Dictionary = events[index]
	for key in state.gap.keys():
		if int(state.gap[key]) > 0:
			state.gap[key] = int(state.gap[key]) - 1
	var key: String = str(event.title).to_lower()
	state.seen[key] = true
	state.gap[key] = int(rules.eventRepeatGap)
	var victim := pick_victim()
	if event.crew != null:
		for place in members.size():
			if members[place].name == event.crew:
				victim = place
	var options := []
	for choice in event.choices:
		var allowed := has_needs(choice.needs)
		var tag: String = choice.get("tag", "")
		options.append({label = (tag + " " if tag != "" else "") + str(choice.label), allowed = allowed, note = "" if allowed else needs_text(choice.needs)})
	return {
		title = event.title, scene = named(event.scene, members[victim].name), victim = victim, options = options,
		has_choices = event.choices.size() > 1 or str(event.choices[0].label) != "",
	}


func _roll_outcome(choice: Dictionary) -> Array:
	for outcome in choice.outcomes:
		if outcome.check != null and amount_of(outcome.check.stat) >= int(outcome.check.value):
			return [outcome, best_at(SPECIAL.find(outcome.check.stat))]
	var chances: Array = choice.outcomes.filter(func(outcome): return float(outcome.chance) > 0)
	var roll := rand(100)
	for outcome in chances:
		if roll < float(outcome.chance):
			return [outcome, -1]
		roll -= int(outcome.chance)
	return [chances[-1], -1]


## Plays out the choice made. Returns { body, lines [what changed], fight (a name, or "") }
func choose(index: int, picked: int, begun: Dictionary) -> Dictionary:
	var event: Dictionary = events[index]
	var choice: Dictionary = event.choices[picked]
	var victim: int = begun.victim
	if begun.has_choices and event.crew == null:
		for need in choice.needs:
			if SPECIAL.has(need.stat):
				victim = best_at(SPECIAL.find(need.stat))           # a stat check names whoever passed it
				break
	var rolled := _roll_outcome(choice)
	if rolled[1] >= 0 and event.crew == null:
		victim = rolled[1]
	var outcome: Dictionary = rolled[0]
	var tag: String = outcome.get("tag", "")
	var body := "" if begun.has_choices else str(begun.scene) + "\n\n"
	body += (tag + " " if tag != "" else "") + named(outcome.text, members[victim].name)
	for memory in outcome.sets:
		state.memories[memory] = true
	return {body = body, lines = apply_effects(outcome.effects, victim), fight = str(outcome.get("fight", "")) if outcome.get("fight") != null else ""}


func _signed(value: int) -> String:
	return "+%d" % value if value > 0 else "−%d" % absi(value)


## Applies an outcome's effects and describes what changed, one line per change
func apply_effects(effects: Array, victim: int) -> Array:
	var lines := []
	var names: Dictionary = data.text.effectNames
	var target: Dictionary = state.crew[victim]
	var who: String = members[victim].name
	var days_lost := 0
	var miles_change := 0
	for effect in effects:
		var stat: String = effect.stat
		var value := int(effect.value)
		if stat == "days":
			days_lost += value
		elif stat == "miles":
			miles_change += value
		elif stat == "health":
			var before := average_health()
			for member in state.crew:
				change_health(member, value, "violence")
			if average_health() != before:
				lines.append("%s %s" % [names.health, _signed(average_health() - before)])
		elif stat == "hurt":
			var before := int(target.health)
			change_health(target, value, "violence")
			if int(target.health) != before:
				lines.append("%s: %s %s" % [who, names.hurt, _signed(int(target.health) - before)])
		elif stat == "rads":
			for place in state.crew.size():
				add_rads(state.crew[place], value, place)
			lines.append("%s %s" % [names.rads, _signed(value)])
		elif CONDITIONS.has(stat):
			var already: bool = target[stat]
			target[stat] = true
			if target.alive and not already:
				lines.append(named(data.crew[{injured = "nowInjured", sick = "nowSick", addicted = "nowAddicted"}[stat]], who))
		elif SUPPLIES.has(stat):
			var old := int(state[stat])
			state[stat] = clampi(old + value, 0, 100 if stat == "wagon" else 99999)
			if int(state[stat]) != old:
				lines.append("%s %s" % [names[stat], _signed(int(state[stat]) - old)])
	if fix_wagon():
		lines.append(data.text.msgWagonFixed)
	if miles_change != 0:
		var old := int(state.miles)
		var low := int(landmarks[int(state.next) - 1].mile)
		var high := maxi(int(landmarks[int(state.next)].mile) - 1, low)
		state.miles = clampi(old + miles_change, low, high)
		if int(state.miles) != old:
			lines.append("%s %s" % [names.miles, _signed(int(state.miles) - old)])
	var lost := 0
	while lost < days_lost and status() == "traveling":
		advance_day(true)
		lost += 1
	if lost == 1:
		lines.append(data.text.eventDayLost)
	elif lost > 1:
		lines.append(str(data.text.eventDaysLost).replace("{n}", str(lost)))
	return lines


# ---- Looking after the crew, and keeping the journey -----------------------------------

func stimpak_heal() -> int:
	var smart := int(members[best_at(4)].special[4])
	return maxi(int(rules.stimpakHeal) + int((smart - float(rules.specialAverage)) * float(rules.intelligenceHealBonus)), 1)


func use_stimpak(index: int) -> void:
	var member: Dictionary = state.crew[index]
	if int(state.stimpaks) < 1 or not member.alive:
		return
	state.stimpaks = int(state.stimpaks) - 1
	change_health(member, stimpak_heal(), "exhaustion")
	member.injured = false


func use_radaway(index: int) -> void:
	var member: Dictionary = state.crew[index]
	if int(state.radaway) < 1 or not member.alive:
		return
	state.radaway = int(state.radaway) - 1
	add_rads(member, -int(rules.radawayRads))


## Everything a saved journey needs, as text
func to_save() -> String:
	return JSON.stringify({version = 1, art = members.map(func(person): return person.art), state = state})


## Picks a saved journey back up. False if it can't be read.
func from_save(text: String) -> bool:
	var saved: Variant = JSON.parse_string(text)
	if not (saved is Dictionary) or not saved.has("state") or not saved.has("art"):
		return false
	members = []
	for index in saved.art:
		if int(index) >= data.crew.roster.size():
			return false
		var person: Dictionary = data.crew.roster[int(index)].duplicate(true)
		person["art"] = int(index)
		members.append(person)
	state = saved.state
	return state.has("crew") and state.crew.size() == members.size()


## The town the caravan is standing in (it hasn't set out again), or -1
func at_town() -> int:
	var index := int(state.next) - 1
	return index if index >= 0 and landmarks[index].town and int(landmarks[index].mile) == int(state.miles) else -1


# ---- Sights, trade, and town services --------------------------------------------------

## The sight the caravan is stopped at, or -1 on the open road
func at_sight() -> int:
	var index := int(state.next) - 1
	return index if is_sight(index) and int(landmarks[index].mile) == int(state.miles) else -1


## The next sight before the next town, or -1
func sight_ahead() -> int:
	var index := int(state.next)
	return index if is_sight(index) else -1


func cargo_used() -> int:
	var total := 0
	for crates in state.goods:
		total += int(crates)
	return total


func cargo_room() -> int:
	return int(state.brahmin) * int(rules.cargoPerBrahmin)


## What you pay for something priced at `price`: a silver tongue gets a discount
func buy_price(price: float) -> int:
	var charm := float(members[0].special[3])
	return maxi(int(floor((price * (100.0 - (charm - float(rules.specialAverage)) * float(rules.charismaDiscount)) + 50.0) / 100.0)), 1)


func sell_price(price: float) -> int:
	var charm := float(members[0].special[3])
	var value := int(floor((price * (float(rules.sellPercent) + (charm - float(rules.specialAverage)) * float(rules.charismaDiscount)) + 50.0) / 100.0))
	return maxi(mini(value, buy_price(price) - 1), 1)


## Mends the wagon as far as the caps go. Returns what to tell the player.
func repair() -> String:
	var points := 100 - int(state.wagon)
	if points <= 0:
		return data.text.townRepairNone
	points = mini(points, int(state.caps) / int(rules.repairCost))
	state.wagon = int(state.wagon) + points
	state.caps = int(state.caps) - points * int(rules.repairCost)
	return data.text.townRepairPartial if int(state.wagon) < 100 else data.text.townRepairDone


func doctor_cost() -> int:
	return living() * int(rules.doctorCost)


func doctor() -> String:
	var needed: bool = state.crew.any(func(member): return member.alive and (int(member.health) < int(rules.maxHealth) or member.sick or member.injured))
	if not needed:
		return data.text.townDoctorNone
	if int(state.caps) < doctor_cost():
		return data.text.townCantAfford
	state.caps = int(state.caps) - doctor_cost()
	for member in state.crew:
		if member.alive:
			change_health(member, int(rules.doctorHeal), "exhaustion")
			member.sick = false
			member.injured = false
	return data.text.townDoctorDone


# ---- Fights, hunting, and the end of the road -------------------------------------------

## What a fight or its loss does to the caravan, as lines to show
func apply_named(effects: Dictionary) -> Array:
	var list := []
	for stat in effects:
		list.append({stat = stat, value = effects[stat]})
	return apply_effects(list, pick_victim())


## What became of each hand, and of the people met along the way: pages of { heading, text }
func epilogues() -> Array:
	var pages := []
	for index in range(1, members.size()):
		var person: Dictionary = members[index]
		var alive: bool = state.crew[index].alive
		var words: String = str(person.get("epilogue" if alive else "epilogueDead", ""))
		if words == "":
			continue
		for extra in person.get("epilogueIf", []):
			var together := true
			if extra.has("with"):
				together = _has_person(extra["with"])
			var ruled_out: bool = extra.has("without") and state.memories.has(extra.without)
			var fits: bool = (not alive) if extra.get("dead", false) else alive
			if state.memories.has(extra.memory) and fits and together and not ruled_out:
				words += "\n\n" + str(extra.text)
		pages.append({heading = person.name, text = named(words, person.name)})
	var behind := []
	for line in data.crew.afterword:
		if state.memories.has(line.memory) and not (line.has("without") and state.memories.has(line.without)):
			behind.append(line.text)
	if not behind.is_empty():
		pages.append({heading = data.crew.afterwordHeading, text = "\n\n".join(behind)})
	return pages


## The final tally: rows of [what, caps], the last one the total
func score() -> Array:
	var survivors := 0
	var health := 0
	for member in state.crew:
		if member.alive:
			survivors += int(rules.scorePerSurvivor)
			health += int(member.health) * int(rules.scorePerHealth)
	var cargo := 0
	var prices: Array = landmarks[-1].get("goods", [])
	for index in state.goods.size():
		if index < prices.size() and float(prices[index]) > 0:
			cargo += int(state.goods[index]) * sell_price(float(prices[index]))
	var rows := [["Caps", int(state.caps)], ["Cargo sold at the end of the road", cargo]]
	for find in data.market.get("curios", []):
		if state.memories.has(find.memory):
			rows.append([find.name, int(find.caps)])
	rows.append(["Crew alive", survivors])
	rows.append(["Crew health", health])
	rows.append(["Brahmin", int(state.brahmin) * int(rules.scorePerBrahmin)])
	rows.append(["Supplies left", int(state.parts) * int(rules.scorePerSparePart) + int(state.stimpaks) * int(rules.scorePerStimpak)])
	rows.append(["Speed bonus", maxi(int(rules.scoreTargetDays) - (int(state.day) - 1), 0) * int(rules.scorePerDaySaved)])
	var total := 0
	for row in rows:
		total += row[1]
	rows.append(["Total", total])
	return rows
