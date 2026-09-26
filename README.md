# Fallout Caravan Trail (GBA)

An Oregon Trail-style caravan game set in the Fallout wasteland, for the Game Boy Advance.
Personal fan project, not for distribution.

**Current phase: 5 (towns and trading), plus a bigger event system.** Outfit your caravan in
Shady Sands, then travel the Long 15 to New Vegas. Five named crew members with
S.P.E.C.I.A.L. stats, health, radiation, and conditions. In the Hub, the Mojave Outpost, and
Primm you can buy supplies, trade cargo, repair the wagon, and see a doctor.

53 random events: raiders, Powder Gangers, Vipers, Jackals, Fiends, Great Khans, super
mutants, Nightkin, ghouls, creatures, and more. Events have Fallout-style stat checks, and
some remember your choices and follow up later. Take the Wild Wasteland trait at the start
for some stranger ones.

Setting: 2281, just before the events of Fallout: New Vegas.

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
| `include/crew_data.h` | The crew: names, descriptions, S.P.E.C.I.A.L., sickness and death messages |
| `include/trail_data.h` | The route: every stop, its distance, arrival text, and town prices |
| `include/store_data.h` | Supplies for sale in towns, base prices, and tips |
| `include/market_data.h` | Trade goods (each town's prices are in `trail_data.h`) |
| `include/game_rules.h` | Balance: pace and rations, health, conditions, radiation, stat bonuses, scoring |

If the events file has a mistake, `make` stops and prints which line to fix, in plain English.

Long text wraps and splits into pages by itself. Short labels must fit on one line
(about 30 characters).

## Credits

- Engine: [Butano](https://github.com/GValiente/butano) by Gustavo Valiente (zlib License).
  See `butano/LICENSE`.
- Font: Butano's variable-width 8x16 font, recolored green.
