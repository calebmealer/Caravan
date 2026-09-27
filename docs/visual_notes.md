# Visual direction notes

Ideas from reference screenshots of *The Oregon Trail* (2021 remake), saved in
`docs/references/` for personal reference.

## Already in the game

- Side-on caravan crossing the land, with layered parallax and a foreground layer in front.
- HUD over the sky: time-of-day icon, pace, rations, supplies.
- Next landmark and distance on the left side of the scene.
- Crew cards along the bottom with portraits, names, health bars, and conditions.
- Status banners with icons over the scene while the caravan keeps moving.
- Speech bubbles over the crew, based on how they're doing.
- A calendar date in the corner.
- A campfire scene under a starry purple sky, for the title screen and for resting.
- Framed Pip-Boy panels with scanlines behind menus and text, with fades between screens.

## Ideas for later

- **Effects on the caravan.** A soft red glow on a sick crew member, someone lying down beside
  the wagon when they're badly hurt, crates falling off during events.
- **Map button and supply meter.** A corner icon for a trail map, and a dot grid showing how
  full the wagon is.
- **More bars on the crew cards**, like radiation and morale.
- **Warm, soft light.** Sunset scenes washed in pink and orange, with the caravan in silhouette
  against the sky.

## Light and atmosphere (visual development, pass 1)

From the second set of references (`oregon_trail_wagon_train_valley.webp`,
`oregon_trail_buttes_golden_haze.jpg`, `oregon_trail_snowy_night_camp.jpg`): the scenes get their
mood from light, not detail. Distant land fades into the sky, the sun glows through haze, and
nights are deep blue with a warm pool of firelight.

Done in the phone version (`web/js/lighting.js` holds the colors for each time of day):

- **Aerial perspective.** Each layer of land fades into the haze color by how far away it is.
- **Sky.** A gradient from overhead to the horizon, big shaded clouds tinted by the light,
  a glowing sun or moon, stars that fade in at dusk, vultures circling by day.
- **Golden hours.** Warm light washes the land at dawn and sunset, with light shafts from a low sun
  and mist lying along the foot of the hills.
- **Night.** The land darkens to deep blue.
- **Camp.** Firelight: warm near the fire and falling off into darkness, with smoke curling up.
- **Regions.** Far scenery changes at the Mojave Outpost: dry California hills with a ruined
  city give way to red-rock buttes and spires.
- **Vignette.** Darkened edges, like a lens, which also keep the HUD readable.

## Nearer scenery and framing (visual development, pass 2)

Drawn by `tools/make_scenery.py`.

- **California roadside:** ruined concrete buildings with lit fronts, shaded sides, empty
  windows and rebar, faded billboards, a rusted pylon, dead trees, dry scrub, and a bent
  guardrail along the road.
- **Mojave roadside:** Joshua trees, boulder piles, a water tower, a ruined gas station, and
  telephone poles with sagging wires; creosote and more Joshua trees right beside the road.
- **The road itself:** cracked asphalt with tar patches, faded dashes, and Interstate 15 shields.
- **Framing:** every several seconds a dark shape slides past close in front (boulders, a Joshua
  tree, a dead tree, a wrecked car, a leaning sign), drawn at double size. At camp, boulders
  and a dead tree frame the edges of the scene.

## The travel HUD (visual development, pass 3)

From the mockups (`mockup_*.png`). Drawn by `tools/make_hud_art.py`.

- **Look:** dark panels framed in brass with cream text on the travel screen, hunts, and fights.
  Menus and event screens keep the green Pip-Boy look.
- **Top left:** a gear badge, the date and region (New California Republic, then Mojave Wasteland
  from the Mojave Outpost), and the weather with the temperature, which rises and falls through
  the day (numbers in `web/data/rules.js`). Below it: pace, rations, and the day.
- **Top right:** Food, Water, Ammo, Meds (stimpaks), and Caps with icons, and the next stop below.
- **Crew cards:** a gear badge, then a larger portrait for each crew member with a health bar,
  a radiation bar, and their main condition.
- **Resolution:** the canvas is now 864x400, twice the layout size, so later art can be finer.
  Older art is drawn at double size until it's redrawn.

The mockups show four bars per person. The game tracks health and radiation for each
person, so the cards show those two.

## The caravan (visual development, pass 4)

Drawn by `tools/make_caravan_art.py` at the finer resolution.

- **Crew:** each person has an eight-step walk, a standing pose, and a seated pose. Marlow, Doc
  Ines, and Rook walk in single file behind the wagon with packs and bedrolls; Juno scouts out
  front with her rifle; Big Tom drives from the wagon seat, holding the reins.
- **Wagon:** canvas over wooden hoops with the Vault-Tec gear painted on the side, a water barrel,
  a lantern, iron-rimmed spoked wheels that turn.
- **Brahmin:** two-headed, in yokes with saddle bags, chained to the wagon tongue.
- **Shadows:** everyone casts a shadow, stretching long and away from a low sun, or away from the
  campfire at night.

## The New Vegas approach (visual development, pass 5)

Drawn by `tools/make_vegas_art.py`. From Sloan (mile 385, `vegasMile` in `web/data/rules.js`):

- **The Strip** rises over the horizon as the miles run down: at first only the Lucky 38's needle,
  then the pod, the Tops, the Ultra-Luxe, and the ruined towers of the outer city. At dusk and
  night their windows, neon, and the Lucky 38's ring of lights glow.
- **The Welcome sign** ("Welcome to Fabulous New Vegas", with the star on top) passes by in the
  last miles, rusted and shot up, with a few bulbs still lit at night.
- **The outskirts:** a broken freeway overpass with rebar hanging from the gap, a ruined motel,
  dead palm trees, billboards, and a sagging chain-link fence, with the Spring Mountains behind.

## The Mojave Outpost statues

From `outpost_statues_*` in the references. Drawn by `tools/make_landmark_art.py`: an NCR Ranger
in a tattered duster and gas-mask helmet shaking hands with a cowboy, both built from rusted
scrap-metal sheets on piles of rubble, lit from the left. Other landmarks can be redrawn the same
way; the list is `LANDMARK_HD` in `web/js/scene.js`.

**Baker:** the giant thermometer, weathered cream with a red tube and bulb, degree marks, a
digital display stuck at 134, a beacon on top, and a ruined diner at its foot. The display and
beacon glow at dusk and night.

**Primm:** the Bison Steve Hotel, with its sign and bison horns, a western casino front, and its
rusted roller coaster: a tall lift hill on lattice supports with a car stuck at the top, a long drop,
a hump in front of the hotel, and a section of track broken away. The windows, sign, and marquee
glow at night.

**Necropolis:** the old ghoul city half-buried in sand: a skyscraper leaning hard, ruined towers,
the Watershed dome caved in with its ribs showing, and a highway sign knocked askew. At night,
fires burn in a few windows and a green glow comes from deep inside the dome.

**Shady Sands:** the NCR capital behind adobe walls with a torch-lit gate and watchtowers, packed
houses, government blocks, the Capitol with its columns and dome, NCR flags, a windmill and water
tower from its farming days. Its windows, lanterns, and torches glow at night. It shows behind the
campfire on the title screen and behind the caravan as you set out.

**The Hub:** the Water Merchants' tower with WATER painted on its tank, a market of striped tents
under strings of lanterns, corrugated shacks, a two-story saloon with a neon falcon on the roof, a
radio mast, and a palisade with a THE HUB gate arch. The lanterns, windows, and neon glow at night.

**Sloan:** the quarry town: a red-rock mountain that rises out of the desert and slopes back down
on both sides, like the buttes around it, with a terraced quarry pit cut into its face and tailings
spilling down; a rusted rock crusher with its
conveyor and gravel piles, workers' trailers, an abandoned haul truck, the SLOAN sign, and a
deathclaw on the top bench looking down at the road. At night a few windows glow, and so do its eyes.

**Goodsprings:** the Prospector Saloon with its false front and porch lantern, the general store,
two small houses, a dead tree, and a hill behind with the water tower and a little cemetery.

**Blending in:** every landmark eases into the desert rather than ending in a straight line.
Hills and dunes slope down to nothing at both ends, walls and fences end at towers and corner
posts, and anything left at ground level is thinned out toward the edges of the picture with a
dither (`feather()` in `tools/make_landmark_art.py`). The Vegas skyline's low buildings trail off
at both ends too.

Every stop now stays in sight behind you for 30 miles after you leave it, shrinking away to the left.

## Cleanup pass

- **Campfire** redrawn at the finer resolution: a ring of stones, crossed logs with glowing embers,
  and tall layered flames flickering over six frames.
- **Fights and hunts:** attackers and animals cast soft shadows on the ground, so they stand out
  from the road and the sand.
- **Dust storms:** a bank of dust rolling low over the ground, with fine streaks and grit racing
  past, instead of a few chunky dust sprites.

## Cleanup pass 2

- **Attackers** (raiders, Vipers, Jackals, Fiends, Powder Gangers, super mutants, feral ghouls)
  redrawn at the finer resolution with the crew's body, in running, aiming, firing, and fallen poses.
- **Wildlife** (geckos, mole rats, bighorners, radscorpions, cazadors) redrawn for hunts and fights.
- **Fight cover:** weathered boulders with scrub, and a burned-out car.
- **Heat haze** makes the air over the horizon waver.
- **Title screen:** Shady Sands sits right of the campfire, clear of the menu.
- **Sun and moon** redrawn: a glowing disc, and a pale moon with craters.

Everything the player sees in the scene is now at the finer resolution, apart from small effects
(stars, sparks, hit marks) and the banner icons.

## Cleanup pass 3

- **Rim light:** the crew, wagon, and brahmin catch a warm edge of light on the side facing a low
  sun at dawn and sunset, and on the side facing the fire at camp (strongest up close). The edges are
  worked out ahead of time by `make_rims()` in `tools/make_caravan_art.py`.
- **Menus:** a Pip-Boy screen: rounded glass in a dark bezel, scanlines, darker corners, a faint band
  of brightness rolling down, and the scene blurred behind. The chosen option lights up as a solid
  green bar with dark text.
- **Banner icons** redrawn in the HUD's colors: a skull, radiation, a water drop, a can of beans, a
  wagon wheel, and a cracked heart.
- **Shot marks** redrawn: a spark burst for hits and a puff of sand for misses, which flare and fade;
  a crisper warning over anyone about to fire.
- The older sprite sheets that nothing uses any more are no longer loaded.

## Event pictures

- Every event now shows a small scene (200x60, drawn at double detail) above or beside its text,
  built live from the game's own art: the scenery for wherever the caravan is, the time of day,
  the crew, the wagon, raiders, creatures, and effects like dust, rad storms, smoke and lightning.
- About 38 scenes live in `web/data/pictures.js`; an event picks one with `picture:` under its
  title in `events/events.txt`. Events without one show the road.
- New sprites from the Fallout: New Vegas pixel references (`docs/references/pixel_*`): a
  deathclaw (standing and lunging), Mr. Handy and a Securitron, in `specials_hd.png`.
  Mr. Handy now shows up for the Mr. Handy event and the deathclaw for Big Trouble; the
  Securitron scene is ready for a Vegas event.

## Red brahmin and Novac

- The brahmin are now Mojave red, like New Vegas's: rusty hide, ribs showing, pink muzzles, and a
  dark tuft between the horns.
- **Novac** is a new town at mile 322, between the Mojave Outpost and Primm. Dinky the Dinosaur
  stands over the motel, leaning on the MOTEL sign, with the water tower behind and the NO VAC
  arrow out front. At night the sign, the arrow's bulbs, and a few motel windows light up.
- Saved games already past mile 322 skip straight on to Primm.

## The deathclaw, redrawn

- Rebuilt at 96x96 (half again as tall as the crew) instead of 64x64, so it towers over people.
- Built part by part (tail, far limbs, body, chest, near leg, head, near arm), each shaded on its
  own: lit along the top left, dithered into shadow at the bottom right, with a scale pattern.
  A dark inner edge keeps the near arm, leg and head apart from the body.
- The deathclaw shape: huge hunched shoulders and long arms over lean hips, backward-bending
  legs with a raised heel, a spiked ridge down the back, dark stripes, pale banded belly and
  throat, bull-like horns, three hooked claws per hand, old scars across the shoulder.
- Four poses: stand, lunge (winding up a swipe), roar (arms up, jaws open), and prowl (low,
  head forward). Its eyes glow in night pictures.
- Everyone in event pictures now has a soft shadow on the ground.

## Mr. Handy, redrawn (twice)

- Second version, from the user's references (`docs/references/mr_handy_*`): the classic design
  instead of a chrome ball with eyeballs on stalks.
- An egg-shaped dome of green-grey painted metal with a dark sensor panel on the front, sitting
  on a wide bolted collar, with a dark cone underneath where everything hangs from.
- Three eyes in hooded pods: one on top, one out on each side on a short stalk, each a glass
  lens with a pupil and a glint under a beige cap.
- Three long arms dangling below, jointed and bolted like spider legs: a buzz saw, a pincer,
  and a flamer with a yellow fuel canister and a red valve. A banded thruster stem down the
  middle with an orange jet.
- 88x88 frames. Four poses: hover; attack (saw raised and spinning, flamer reaching forward and
  firing); broken (tilted, cracked top eye, a drooping side pod, scratches, rust, sparks,
  smoke, a sputtering jet); serve (a cocktail on a tray). The jet, pilot light and fire glow at
  night.

## The brahmin, redrawn

- From the user's references (`docs/references/brahmin_*`): hairless, wrinkled, mottled red hide
  with purplish bruises and pale lumps, folds down the neck, a pink udder, thick legs with dark
  hooves, a tufted tail.
- Two heads, both facing forward in profile: the far one higher and further ahead, in shadow;
  the near one lower and a little bigger (it is closer), with a jawline and a dark edge to keep it
  apart. Long cow faces, pink muzzles, ears sticking out,
  ears, dark horns curving up, little studs of bone.
- The pack: a fleece-edged saddle pad, a draped green canvas blanket with folds, belly straps,
  and two mustard-yellow barrels lying across the back (their round ends facing us), roped on.
- Grazing: both heads tip down to the ground.
- Same 80x64 frames as before, so the harness and reins still meet the yoke and the head.

## Brahmin loads

- The pack is its own sheet now (`brahmin_loads_hd.png`, drawn on top of the brahmin in the same
  pose), with five loads, each on its own blanket color: two barrels; stacked crates; hay bales
  with twine; sacks with a lantern hanging off a pole; and a mixed pile (a crate, a barrel, a
  rolled bedroll, a canteen).
- Each brahmin's load is picked at random at the start of a journey (`loads` in the saved
  game), so every trip's herd looks different. Older saves get theirs the first time they load.
- In event pictures, a brahmin can be given a load with `load: 0`-`4`, or left to pick one.

## The wagon, reworked

- The NCR's two-headed bear, with the flag's red star and stripe, painted on the canvas in place
  of the Vault-Tec gear (drawn from shapes at 4x and shrunk, with a gap cut between the heads).
- A prairie schooner's bonnet, after the user's Oregon Trail references
  (`docs/references/wagon_*`): four canvas panels bulging between the hoops (a scalloped top,
  each panel lit on its left and shaded toward the seam), the back end flaring and gathered
  with pleats, the front a rim of canvas round the dark opening. Compact and round: shortened
  by a panel, same height. Patches of other cloth, dust climbing up from the bottom, rope
  tie-downs to the rail.
- The bear as on the NCR flag (`docs/references/ncr_flag.png`): tan-brown, lit along its back,
  outlined, walking on a green grass mound under the red star, over the red stripe.
- A scavenged build: planks of different woods with knots, iron brackets and rivets, a faded
  red truck tailgate bolted on the back with its license plate, a spare wheel strapped to the
  side, one replacement spoke in the back wheel, crates glimpsed inside the front opening.
- Gear: a frying pan and a pot on hooks, a shovel, two canteens, a string of bottlecaps, and a
  hunting rifle by the seat.
- It wears with the wagon's condition: clean (67% and up), worn (a tear, a loose rope, more dust,
  paint flaking), battered (below 34%: a ragged hole showing the cargo, a hanging flap, a
  plank broken out).
- The lantern, pots and canteens sway as it rolls. 48 frames: 3 wears x 4 swings x 4 wheels.
- In pictures the wagon can be `worn` or `broken`; the broken-wagon event uses the battered one.

## Rim light fixed for overlapping sprites

- Rims are now built on their own layer in drawing order: each sprite erases the rims of what
  is behind it before adding its own. Before, a brahmin further back could glow through the one
  in front, and the edges of a load lit up against the brahmin underneath.
- Brahmin and load rims are worked out together (`make_brahmin_rims`), so the brahmin's back
  under the pack never lights up.

## Wagon and brahmin polish (an hour's pass)

Wagon:
- Depth: the far-side wheels peek out behind the near ones, in shadow, with dark running gear,
  axles and a reach pole underneath.
- Wheels redrawn: an iron tire over a thick wooden rim with its segment joints, twelve tapered
  spokes shaded on the side away from the light, a turned hub with an iron band.
- A rolled canvas hem over the bed rail, a brake lever and shoe by the back wheel, a water bucket
  swinging under the back, and a small NCR flag streaming off a pole at the back.
- Paint flakes off the bear in chips as the wagon wears, rather than single specks.
- Parked at camp, the tongue rests on the ground, and a lamp inside lights the canvas from
  within, the painted bear dark against it (`wagon_glow.png`).
- The lantern glows at night on the road and at camp.
- The canvas breathes with the wind as it rolls, and yellows then dulls as the wagon wears.
- Each wheel has a small darker contact shadow where it meets the road.
- The water barrel has bulging staves, iron hoops and a brass tap; an iron pot on a bail and a
  black skillet hang off the side. Lanterns and the lamp-lit canvas flicker.
- In pictures the wagon can be `parked`; the camp and night-thief pictures show the parked wagon
  and a sleeping brahmin.

Brahmin:
- Legs rebuilt with joints: a muscled forearm, a knee and a slim cannon bone in front; a heavy
  thigh and a backward-bending hock behind; cloven hooves. A proper walk: diagonal pairs, the
  passing leg lifted and bent. The far legs sit a little apart from the near ones so all four read.
- The body and its load dip a pixel at full stride.
- Three hides, red, brown and pink, picked at random per journey like the loads (`hides`).
- Shorter, curved horns; a deeper muzzle on the pink hide.
- Blankets in colors that stand off the hide (green, teal, charcoal, khaki, denim).
- At camp they lie down to rest, one getting up now and then; standing about, one sometimes
  flicks its tail and dips a head. Sack lanterns and canteens swing as they walk, and the lanterns
  glow at night.
- Hitched: a leather trace down each flank from the collar to the hip, and a chain back to the
  brahmin or the wagon behind.
- The one walking behind the others is shaded a little darker, for depth.
- Lying down, the near head rests low with its eyes shut while the other keeps watch.
- The hay load is three distinct tied bales.
- Hitched brahmin wear a wooden yoke across both necks. Each hide has its own blotch pattern, so
  the herd doesn't look cloned.
- Soft, round dust puffs from the hooves and the wheels.

Fixes: a start-of-day glitch where the clock dipped below zero and the wagon and lantern
animation briefly pointed at a frame that doesn't exist.

## Overnight sprite pass

- Securitron redrawn (police screen face, weapon pods, one wheel; stand, attack, wave; the
  screen glows at night). `securitron_hd` replaces `specials_hd`.
- Enemies: gang gear per faction, a new super mutant, a ghoul face, fallen poses that fit.
  `auto_shade` rounds off flat clothes on enemies and crew.
- Creatures rebuilt from shaded parts (`creature_part`): gecko, molerat, bighorner,
  radscorpion, cazador. Same 64x48 cells and hit boxes.
- Portraits: `portraits_hd.png`, 56x56, in tools/make_hud_art.py (`paint_portrait_hd`).
  `portraits_large.png` is gone.
- Crew sprites carry the portrait details (goggles, glasses, stethoscope, suspenders, tags).
- Cover: rounded pre-war car in flaking teal paint; boulders with strata and lichen.
- Campfire: a flame field with tongues and wisps, logs, embers; flames drawn without outline.

## Fights and weather

- Fights: attackers get a thin red ring made from their own sprite outline (built once per
  sheet), the scenery dims a shade, shots leave a tracer and muzzle flare toward whoever they
  hit, and a hit flashes the target white.
- Weather lives in web/js/weather.js. Chances are in rules.js (`rainChance...`,
  `radstormChanceMojave`, alongside dust and heat). It started out only for looks; see below.
  - Rain: overcast sky, slanting rain at two depths, splashes, puddles fixed to the road that
    mirror the sky and ripple, lightning now and then.
  - Radstorm (Mojave): green sky and haze, green lightning with a Geiger tick, glowing grit.
  - Dust storms now gust, with a wall of dust rolling along the horizon and billows along the
    ground.
  - Storm skies darken the land (lanterns glow), and the sun or moon shows only faintly.

## Weather that matters

- Each day's weather is part of the journey now (caravan.js): `forecast()` rolls it ahead
  (shown as "Sky" on the trail menu, and saved so reloading can't reroll it), `startDay()` sets
  it in and applies it once. The scene only draws what the state says.
- Effects, all in rules.js: rain fills canteens (`rainWater` per person); radstorms give
  `radstormRads` unless the crew rests (sheltered under the tarps); dust, rain and radstorms
  slow the day (`weatherMiles`); heat waves make everyone drink `heatThirst` more, resting too.
  Balance, from 5,000+ simulated journeys: about half a day slower on average and roughly 3
  percentage points fewer arrivals than before (60% vs 63% for the sim's random player).
- Event pictures show the day's weather (rain and puddles, dust, radstorm, heat) unless the
  picture has its own or says `weather: false`. New `rain` and `puddles` effects; people and
  animals standing in a puddle show in it upside down. The day after rain the road keeps
  some puddles (in pictures too).
- `weather:` in events.txt: an event that waits for rain, dust, radstorm, heat or clear, extra
  likely on such a day (`weatherEventBoost`). Four draft weather events at the end of
  events.txt. The GBA tool leaves those events out, since the GBA game has no weather.
- On the trail: wet asphalt sheen in rain, rain at camp at night, thunder after lightning, a
  looping rain sound (tools/make_weather_sounds.py), a rainbow the morning after rain, crew
  lines about the weather (`sayWeather` in crew.js), and a weather tally at the journey's end.

## Ideas for the next passes

- **Weather in the minigames.** Hunting in the rain or a dust storm (harder to see, animals
  closer); fights are left clear on purpose, for readability.
