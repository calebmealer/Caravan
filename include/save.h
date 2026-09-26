/*
 * Saving and loading the journey. The game saves itself whenever the trail
 * menu comes up, and erases the save when the journey ends, win or lose.
 */

#ifndef SAVE_H
#define SAVE_H

#include "caravan.h"

namespace save
{

// Loads the saved journey. Returns false if there isn't one (or it's from an
// older version of the game that saved things differently).
bool load(caravan& state);

void store(const caravan& state);

void erase();

bool exists();

}

#endif
