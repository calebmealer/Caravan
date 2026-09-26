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
    int chance;                     // 0 for automatic stat-check outcomes
    const char* text;
    bn::span<const amount> effects;
    bn::span<const int> sets;       // memories this outcome creates
    stat check_stat;                // for stat-check outcomes: the stat...
    int check_value;                // ...and how high someone needs it (0 if not a check)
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
    bn::span<const int> after;      // memories that must be set
    bn::span<const int> unless;     // memories that must not be set
    bool wild;                      // Wild Wasteland only
};

}

#endif
