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

## Ideas for the next passes

- **Characters and wagon.** Bigger, more detailed sprites, rim light on the side facing the sun,
  long shadows at sunset.
- **Reflections and weather.** Puddles after rain, a real dust storm wall, heat shimmer.
- **Fights.** Attackers can be hard to pick out against the busier scenery; a slight outline or
  shadow would help.
