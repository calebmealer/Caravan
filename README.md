# Fallout Caravan Trail

> This repository also holds a separate project, an interactive Warhammer 40,000 galaxy map,
> in [`galaxy-map/`](galaxy-map/README.md).

An Oregon Trail-style caravan game set in the Fallout wasteland. Personal fan project, not
for distribution. Setting: 2281, just before the events of Fallout: New Vegas.

You're a caravan master carrying a sealed satchel 420 miles down the Long 15, from Shady
Sands to New Vegas. The trip takes about three weeks of game time.

- **Hire your crew.** Pick four hands from eight (Juno, Big Tom, Doc Ines, Rook, Kasi, Dutch,
  Fenn, Colm). Each has S.P.E.C.I.A.L. stats that unlock choices in events, and each has their
  own story that plays out over the trip, a few scenes at a time. Some pairs have a scene
  together if you bring both.
- **Outfit and trade.** Buy supplies in Shady Sands, then buy low and sell high in the eight
  towns along the way (Junktown, Dayglow, the Hub, Mojave Outpost, Novac, Primm, Goodsprings,
  New Vegas).
- **Stop at the sights.** Necropolis, Baker, Nipton, Camp Searchlight and Sloan aren't towns:
  you can explore them or camp there, and each has its own events.
- **Deal with the road.** About 150 events with choices, stat checks and consequences. Some
  only happen in one stretch of the trail or one kind of weather, and many set up a later
  scene that comes back to find you. Events are paced: a crew scene every couple of days, a
  road event about every other day, and follow-ups you've earned always arrive.
- **Two minigames.** Hunting for food, and fights where you tap attackers to shoot them
  (started by events with a `fight:` line).
- **Weather and danger.** Rain, dust, heat waves and radstorms; thirst, hunger, sickness and
  injury. Most caravans arrive; not everyone always does.
- **An ending that remembers.** The final pages tell what became of each crew member and
  of the people you helped, robbed or ignored on the way.

The trail is an animated scene with day and night, weather, landmarks rising on the horizon
and other travelers passing by. Each event has its own small picture.

## The phone version (current)

The game runs in a web browser, sized for a phone held sideways, and works on a computer
too (click, or use the arrow keys with Space or Enter). It lives in `web/` and is published
as a claude.ai Artifact. Tap the screen once to start (this also turns on the sound). The
game saves itself each day on the trail; the title screen offers to continue a saved journey
or start over.

Files you can edit, no programming needed:

| File | What's in it |
|---|---|
| `events/events.txt` | Every event: road events, crew stories, sights, follow-ups |
| `web/data/crew.js` | The eight hands: names, descriptions, S.P.E.C.I.A.L. stats, what they say, their endings, and the "Road Behind" page |
| `web/data/text.js` | Intro, town tips, endings, and all other screen text |
| `web/data/trail.js` | Towns and sights, their mileage, and what each town sells |
| `web/data/store.js` | The Shady Sands store |
| `web/data/market.js` | Trade goods, and the keepsakes that show up in the final score |
| `web/data/rules.js` | Balance numbers: prices, health, pace, rations, how often events come up |
| `web/data/fights.js` | Who attacks in fights, how tough they are, and what you win or lose |
| `web/data/hunting.js` | Animals to hunt, how much meat they give, and how long a hunt lasts |
| `web/data/pictures.js` | The little scenes shown with events (pick one per event with `picture:` in events.txt) |

Each file has instructions at the top. If events.txt has a mistake, the game says which line
to fix when it loads. To check the file without opening the game, run
`python3 tools/events_tool.py --input=events/events.txt --output=/tmp/events.h`.

A few limits worth knowing when writing events: titles up to 24 characters, choice labels up
to 26 (17 if the choice needs a stat), and every event needs at least one choice anyone can
take.

The art and sound in `web/assets/` are made by scripts in `tools/`: `make_web_assets.py`
(from the GBA art and music), `make_minigame_art.py`, `make_scenery.py`, `make_hud_art.py`,
`make_caravan_art.py` (the caravan, deathclaw, Mr. Handy and Securitron), `make_vegas_art.py`,
`make_landmark_art.py`, `make_map_art.py`, `make_pip_items.py` and `make_weather_sounds.py`.

To try it on a computer: run `python3 -m http.server` inside `web/` and open
http://localhost:8000 (the page is published without its own `<html>` wrapper, but
browsers cope).

## The GBA version (frozen)

The original Game Boy Advance version is kept below as it was at the end of phase 8. It
still builds and plays, but new work goes into the phone version. It has the first five crew
members and about half the events; everything written since is phone-only.

## Playing it

Open `caravan_trail.gba` in [mGBA](https://mgba.io). Default keyboard controls:

| GBA button | Keyboard |
|---|---|
| START | Enter |
| A | X |
| B | Z |
| D-pad | Arrow keys |

## Building it on your own computer

You only need this if you want to change the game and rebuild the ROM yourself.

1. **Install devkitPro.** Get the installer from https://devkitpro.org/wiki/Getting_Started
   and tick **GBA development** when it asks which parts to install.
2. **Install Python 3** from https://python.org. On Windows, tick "Add Python to PATH".
3. **Open a terminal in this folder.** On Windows, use the "MSYS2" terminal that devkitPro
   installs. Use `cd` to move into this folder.
4. **Run `make`.** The first build takes a minute or two; later builds are faster.
   It produces `caravan_trail.gba`.

If `make` says it can't find `python`, run `make PYTHON=python3` instead.

## Where things live

| Folder | What's in it |
|---|---|
| `src/` | The game's code |
| `include/` | Shared definitions, including the Pip-Boy fonts |
| `graphics/` | Images (fonts now; sprites and backgrounds later) |
| `audio/` | Music and sound effects (later) |
| `butano/` | The Butano game engine (a pinned copy; don't edit) |
| `events/` | The random events file |
| `tools/` | Build helpers: the events converter and cloud setup scripts |

## Files you can edit

These hold the game's writing and numbers, with notes at the top of each explaining the format.
Edit them, run `make`, and the new text is in the ROM.

| File | What it controls |
|---|---|
| `events/events.txt` | Random events: scenes, choices, outcomes (plain text; format explained at the top) |
| `include/game_text.h` | Title screen, intro, menus, messages, endings |
| `include/crew_data.h` | The crew: names, descriptions, S.P.E.C.I.A.L., speech bubble lines, sickness and death messages |
| `include/trail_data.h` | The route: every stop, its distance, arrival text, and town prices |
| `include/store_data.h` | Supplies for sale in towns, base prices, and tips |
| `include/market_data.h` | Trade goods (each town's prices are in `trail_data.h`) |
| `include/game_rules.h` | Balance: pace and rations, health, conditions, radiation, stat bonuses, scoring |

If the events file has a mistake, `make` stops and prints which line to fix, in plain English.

Long text wraps and splits into pages by itself. Short labels must fit on one line
(about 30 characters).

## Art

All the art in `graphics/` is placeholder, drawn by `tools/make_placeholder_art.py`. Replace
any image with your own and rebuild. Keep the same size and a 16-color palette where the first
color is transparent. [Usenti](https://github.com/gb-archive/usenti) is a good editor for GBA
images.

| Image | Size | What it is |
|---|---|---|
| `bg_sky.bmp` | 256x256 | Sky and far mesas (scrolls slowest). Top 120 rows show. |
| `bg_mid.bmp` | 256x256 | Ruins and the middle distance |
| `bg_near.bmp` | 256x256 | The highway |
| `bg_front.bmp` | 256x256 | Scrub in front of the caravan (scrolls fastest) |
| `wagon.bmp` | 64x32 per frame, 2 frames | The wagon, wheels turning |
| `brahmin.bmp` | 32x32 per frame, 4 frames | A walking brahmin |
| `crew.bmp` | 16x32 per frame, 4 frames per person | The crew walking, in crew_data.h order |
| `landmarks.bmp` | 64x128 per stop (two 64x64 halves) | Each stop as seen on the horizon, in trail_data.h order |
| `sun_moon.bmp`, `star.bmp`, `clouds.bmp` | 16x16, 8x8, 32x16 | The sky |
| `health_bar.bmp`, `sky_icon.bmp`, `dust.bmp` | small | Crew card bars, sun and moon, dust |
| `portraits.bmp` | 16x16 per face | Crew card faces, in crew_data.h order, then grey versions for the dead |
| `calendar.bmp`, `calendar_digits.bmp` | 32x32 per month, 8x16 per digit | The calendar in the corner |
| `banner.bmp`, `banner_icons.bmp`, `bubble.bmp`, `bubble_tail.bmp` | 16x16, 8x16 pieces | Message banners and speech bubbles |
| `fire.bmp`, `spark.bmp` | 32x32 per frame, 4 frames | The campfire |
| `bg_panel.bmp` | 256x256 (top-left 240x160 shows) | The Pip-Boy frame behind menus |
| `logo.bmp` | 32x32 pieces, 6 across and 2 down | The title logo |

The backgrounds repeat every 256 pixels, so make their left and right edges match. Once
you've replaced an image, don't run the placeholder script again, or it will draw over yours.

## Sound

The music and sound effects in `audio/` are placeholders, made by `tools/make_audio.py`:
two original songs in the MOD tracker format ("Campfire" for the title and towns, "The Long
15" for the trail) and short WAV sound effects. Replace any of them with your own and
rebuild. Music can be `.mod`, `.xm`, `.s3m`, or `.it` (made in a tracker like
[OpenMPT](https://openmpt.org)); sound effects are mono `.wav` files. Keep the same file
names, or update `src/sound.cpp`. Volumes are in `include/game_rules.h`.

## Credits

- Engine: [Butano](https://github.com/GValiente/butano) by Gustavo Valiente (zlib License).
  See `butano/LICENSE`.
- Fonts: Butano's variable-width 8x16 and 8x8 fonts, recolored green.
