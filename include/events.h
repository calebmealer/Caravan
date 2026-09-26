/*
 * Random events: picking one that fits the caravan's situation, and playing
 * it out on screen.
 */

#ifndef EVENTS_H
#define EVENTS_H

#include "bn_random.h"

struct caravan;

namespace ui
{
    class screen;
}

// Returns the index of an event that can happen right now, or -1 if none can.
int pick_event(const caravan& state, bn::random& random);

// Shows the event, lets the player choose, and applies the outcome.
void run_event(ui::screen& screen, caravan& state, bn::random& random, int index);

#endif
