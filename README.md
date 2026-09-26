# Fallout Caravan Trail (GBA)

An Oregon Trail-style caravan game set in the Fallout wasteland, for the Game Boy Advance.
Personal fan project, not for distribution.

**Current phase: 1 (setup).** The ROM boots to a title screen. START moves to a placeholder
"ready" screen, and B goes back to the title.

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
| `tools/` | Setup scripts for cloud sessions |

**Editing text:** the lines players see are grouped near the top of `src/main.cpp`, marked
"Screen text. Safe to edit". From Phase 3 on, events will live in their own data file.

## Credits

- Engine: [Butano](https://github.com/GValiente/butano) by Gustavo Valiente (zlib License).
  See `butano/LICENSE`.
- Font: Butano's variable-width 8x16 font, recolored green.
