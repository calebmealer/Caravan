/*
 * The caravan's state (supplies, crew, position) and what happens to it each
 * day on the trail.
 */

#ifndef CARAVAN_H
#define CARAVAN_H

#include "bn_random.h"
#include "bn_string.h"

#include "game_rules.h"
#include "crew_data.h"
#include "market_data.h"
#include "events_data.h"

enum class outcome
{
    traveling,
    arrived,
    died,
    stranded,
    no_brahmin,
};

enum class death_cause
{
    exhaustion,
    starvation,
    thirst,
    wounds,
    sickness,
    radiation,
    withdrawal,
    violence,
};

struct crew_member
{
    bool alive = true;
    bool just_died = false;         // not yet announced to the player
    int health = rules::max_health;
    int rads = 0;
    bool injured = false;
    bool sick = false;
    bool dehydrated = false;
    bool addicted = false;
    bool rad_warned = false;        // already told the player about rad sickness
    death_cause cause = death_cause::exhaustion;
};

struct caravan
{
    int day = 1;
    int miles = 0;
    int next_landmark = 1;          // index into trail::landmarks

    crew_member crew[crew::count];  // crew[0] is you

    int caps = rules::starting_caps;
    int food = 0;                   // pounds
    int water = 0;                  // bottles
    int ammo = 0;
    int stimpaks = 0;
    int radaway = 0;
    int brahmin = 0;
    int spare_parts = 0;
    int wagon = 100;                // condition, 0 to 100
    int goods[market::goods_count] = {};  // crates of each trade good

    int pace = rules::default_pace;
    int rations = rules::default_rations;

    bool wild_wasteland = false;
    bool memories[events::flag_count] = {};  // choices events remember, set with "sets:"
    bool event_seen[events::count] = {};
    int event_gap[events::count] = {};    // events left before each one can happen again
};

using message_text = bn::string<64>;

// The picture on a message banner in the travel scene
enum class banner_icon
{
    none,
    skull,          // sickness
    radiation,
    water,
    food,
    wagon,
    weak,
};

struct day_result
{
    message_text message;           // shown on the trail screen, may be empty
    banner_icon icon = banner_icon::none;
    bool stop = false;              // stop traveling so the player notices
    bool reached_landmark = false;
    int landmark = 0;               // which stop was reached, if any
    int event = -1;                 // which random event happened, if any
    bool death = false;             // someone died today
    outcome result = outcome::traveling;
};

// Moves the caravan through one day, either traveling or resting.
day_result advance_day(caravan& state, bn::random& random, bool resting);

// Uses a spare part if the wagon has broken down. Returns true if it did.
bool fix_wagon(caravan& state);

// Whether the journey can go on: traveling, or how it ended.
outcome check_status(const caravan& state);

// "Good", "Fair", "Poor" or "Very poor".
const char* health_word(int health);

int miles_to_next_landmark(const caravan& state);

#endif
