# Galaxy map

An interactive, zoomable map of the Warhammer 40,000 galaxy, with room for your own homebrew.
Personal fan project, not for distribution. It is a separate project from the caravan game;
it only shares this repository.

## Using it

- **Pan:** drag the map, or use the arrow keys.
- **Zoom:** scroll, pinch, double-click, the + and − buttons, or the + and − keys.
  "Whole galaxy" zooms back out.
- **Find:** type in the search box (names, kinds, factions, tags, and words in your notes).
- **Read:** click any world, region or warp storm. Canon places have a "Your notes" box that
  saves as you type.
- **Add:** press "Add a place", click the map, fill in the form. Places can be worlds, stations,
  fleets, regions or warp storms (regions and storms have a size).
- **Move:** select anything and press "Move", then click its new spot. Canon places you move
  can go "Back to canon position".
- **Layers:** turn the starfield, segmentum borders, Great Rift, regions, canon worlds, your
  homebrew, labels, hive fleet paths and distance rings on and off.
- **Prominence:** every place has a prominence from 1 (always shown) to 10 (only very close),
  set with the numbered buttons on its record. Lower numbers appear sooner as you zoom in.
- **Unplaced worlds:** canon places the lore only puts in a segmentum (or nowhere) are listed in
  the "Unplaced worlds" box on the left. Opening one lights up its segmentum on the map.

Homebrew places have a pale blue ring and pale blue labels, so they stand out from canon.

## Keeping your homebrew

What you add is kept in your browser. Press **Save & share** to copy it all as text. Paste
that text over the contents of `data/homebrew.js` to make it permanent and visible to anyone
who opens the map (or send it to Claude to commit for you).

## Files you can edit

| File | What's in it |
|---|---|
| `data/canon.js` | Canon worlds, regions and warp storms, and the path of the Great Rift |
| `data/homebrew.js` | Your places, your corrections to canon positions, your notes on canon worlds |
| `data/unplaced.js` | Canon places with no position closer than a segmentum |

Coordinates are in light-years from the galactic core; negative y is north (up). Canon positions
are a rough fan placement, not traced from any official map.

To try it on a computer: run `python3 -m http.server` inside `galaxy-map/` and open
http://localhost:8000.
