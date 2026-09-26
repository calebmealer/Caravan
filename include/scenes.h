/*
 * The game's screens, in the order the player sees them.
 */

#ifndef SCENES_H
#define SCENES_H

#include "bn_random.h"

#include "caravan.h"
#include "ui.h"

namespace scenes
{

// The title screen. Returns true if the player chose to continue a saved journey.
bool title(ui::screen& screen, bn::random& random, bool can_continue);

void intro(ui::screen& screen);

// Lets the player take the Wild Wasteland trait.
void traits(ui::screen& screen, caravan& state);

// A town's menu: supplies, trade, repairs, the doctor. `starting` is for
// Shady Sands, before the journey begins.
void town(ui::screen& screen, caravan& state, int landmark, bool starting);

// Runs the journey until it ends one way or another.
outcome trail(ui::screen& screen, caravan& state, bn::random& random);

void ending(ui::screen& screen, const caravan& state, outcome result);

}

#endif
