# Caravan Trail, the Godot version (in progress)

A rebuild of the game in the Godot engine. Open this folder in Godot 4.8 or newer.

So far: the trail scene (scenery sliding past, the caravan walking, day turning to night,
the wagon's lantern as a real light). The full game is still the web version in `web/`.

- `data/` is the game's writing and numbers, copied out of `web/data/` and `events/events.txt`
  by `node tools/export_game_data.mjs`. Edit the originals, then run that.
- `assets/` is copied from `web/assets/img/`, which the scripts in `tools/` draw.
- To build the web version from a terminal: `sh tools/godot_setup.sh templates`, then
  `godot --headless --path godot --export-release Web ../build/godot/index.html`.
