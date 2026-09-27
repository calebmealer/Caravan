# Overnight report

## Part 1: bugs and issues

How I looked:

- Three code reviews run side by side: game flow and saves; the events system and
  events.txt; rendering, the minigames, audio, and layout.
- A headless simulator that plays thousands of complete journeys with random choices,
  checking after every day for broken numbers (missing, invalid, negative), health out
  of range, miles going backward, and events where every choice is disabled.
- Browser runs: a full journey to the Vegas ending, a journey to the death ending,
  saving and resuming, a damaged save, the minigames, and three screen sizes (iPhone SE
  and Pro Max landscape, and portrait).

What held up: no crash or soft-lock turned up anywhere — not in 12,000+ simulated
journeys, not with Wild Wasteland on (every one of the 53 events fired), and not in the
browser runs. Every `fight:`, `picture:`, `after:` and stat check in events.txt is valid.

### Fixed

Saves (the most important ones, for playing on a phone):

- **A damaged save could lock the title screen** on "Tap to start" every time the game
  opened. Damaged or malformed saves are now ignored.
- **An older cloud copy could win over a newer save on the phone** (say, after playing
  offline), sending you back days. The newest copy now wins.
- **A finished journey could come back** as "Continue" if erasing the cloud copy failed.
  Erasing now writes a timestamped "erased" marker that beats any older copy.
- **Reloading, or iOS closing the tab, on an arrival, town, or event screen skipped it**:
  Continue put you past the town with no chance to shop, or past the event. The waiting
  arrival or event is now saved and shown again on Continue. (Tested: a save waiting on
  the Mr. Handy event resumes straight into it.)
- Cloud saves are written in order, so an older one can't land on top of a newer one.
- The title menu no longer waits (up to 10 seconds on claude.ai) for the save lookup;
  New shows at once and Continue appears when the answer comes.

Gameplay:

- **"Reaching New Vegas on your last legs still counts" never worked**: the wagon
  couldn't move on a day you died, so you got the death screen a few miles from Vegas.
  Now, on the final stretch, if that day's travel reaches Vegas you arrive and survive.
- **Speed bonus was one day short** (20 points).
- **Losing a brahmin in an event didn't drop cargo**: you could carry 30 crates on two
  brahmin and sell them all in Vegas. The extra crates are now left by the road, with a
  line saying so.
- **Follow-up events almost never happened.** Choices like shooting the Powder Gangers or
  trading with the Khans set up a later payoff event, but only 1–19% of players who made
  the choice ever saw it (the Mojave ones about 1–2%). Follow-ups are now extra likely
  once possible (`followUpBoost` in rules.js, set to 6): California ones now land for
  about half of players, the Mojave ones several times more often than before.
- **Hunting: animals could still bite the crew after the hunt ended**, and it showed up
  in the results.
- **Fights: a raider still behind the rock could be shot** as they started to rise.
- **Stopping the wagon repeated the last banner** ("A wheel cracked...") on the trail menu.

Events (engine):

- **Saved journeys remembered seen events by their position in events.txt**, so adding an
  event above others mid-journey could let once-only events repeat. They're remembered by
  title now; old saves convert.
- Outcome lines now say what actually happened: no "Crew health +30" when everyone was
  already at full health, no "Health −40" when someone only had 20, no repeated
  "is injured", and "days lost" counts days actually lost.
- Names like `constructor` or `toString` could slip through the stat and picture checks.

Events (events.txt, small data fixes):

- NCR Patrol could happen twice, setting both "helped" and "refused" (and letting you
  sell Stimpaks for 75 caps repeatedly). It happens once now.
- Three choices gave their reward even when you couldn't pay: Crimson Caravan Haggle
  (caps), Great Khans Talk trade (food), Nightkin Look closer (ammo). They now need what
  they spend.
- Deathclaw Tracks ("Sloan is close") could fire after Sloan; now miles 345–384.
  Feral Ghouls ("near Necropolis") could fire by the Hub; now miles 60–140.
  The Jet Crash could fire weeks later in the Mojave; now California, like the peddler.

iPhone:

- **Sound may not have started at all on iPhone**: it was only unlocked at the start of a
  touch, which iOS doesn't count. It now also unlocks at the end of a tap.
- Sound stayed silent after a phone call or switching apps; it wakes up now.
- Taps anywhere on the page now start the game or stop the wagon (in portrait the game is
  a band in the middle and taps outside it did nothing).
- Performance: the heat shimmer drew the canvas onto itself 27 times a frame (now once);
  the vignette is drawn once and reused; rim light skips work at night; a canvas was being
  reallocated twice a frame; scenes free their offscreen canvases when they end (iOS
  limits canvas memory); the hunt timer rebuilt its HUD 60 times a second.
- A first-frame timing glitch could make sprites vanish for a frame.

### Not changed (worth knowing, your call)

- **The GBA events tool and the web game disagree on limits.** The web allows longer
  titles and choice labels than the GBA tool, and the GBA tool ignores `fight:` and
  `picture:`. Since the GBA version is frozen I left it; if you ever build it again, a
  web-valid events.txt might not pass `make`.
- The two late Mojave follow-ups (Powder Ganger Revenge, Khan Warning) still only land
  for about 1 in 6–12 players who set them up, because they're set up so close to Vegas
  that few events are left. Raising their `weight:` or moving the setup events earlier
  would help.
- Brahmin Calf: "wobbling on its eight legs" — brahmin have four (two heads). Left as
  written in case it's a joke.
- Web Audio on iPhone is muted by the ring/silent switch. That's iOS behaviour; it can be
  overridden (`navigator.audioSession.type = 'playback'`) if you'd like the game to play
  sound with the switch on silent.
