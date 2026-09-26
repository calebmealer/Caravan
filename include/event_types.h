/*
 * The shape of event data. The events themselves are written in
 * events/events.txt and converted into generated/events_data.h at build time.
 */

#ifndef EVENT_TYPES_H
#define EVENT_TYPES_H

#include "bn_span.h"

namespace events
{

enum class stat
{
    caps,
    food,
    water,
    ammo,
    stimpaks,
    radaway,
    brahmin,
    parts,
    wagon,
    health,
    days,
    miles,
    hurt,           // one crew member's health
    rads,           // everyone's radiation
    injured,        // one crew member gets injured
    sick,           // one crew member falls sick
    addicted,       // one crew member gets hooked on chems
    strength,       // S.P.E.C.I.A.L., only for "needs:"
    perception,
    endurance,
    charisma,
    intelligence,
    agility,
    luck,
};

// A supply and a number: an effect ("ammo -20") or a need ("ammo 20").
struct amount
{
    stat which;
    int value;
};

struct outcome
{
    int chance;
    const char* text;
    bn::span<const amount> effects;
};

struct choice
{
    const char* label;              // empty for events with no choices
    bn::span<const amount> needs;
    bn::span<const outcome> outcomes;
};

struct event
{
    const char* title;
    const char* scene;
    int weight;
    int min_mile;
    int max_mile;
    bool once;
    bn::span<const amount> needs;
    bn::span<const choice> choices;
};

}

#endif
