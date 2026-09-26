/*
 * GAME RULES AND BALANCE
 *
 * The numbers that decide how hard the trail is. Change them and rebuild to
 * try a different balance. The pace and ration tables also hold the names
 * and descriptions players see when choosing them.
 */

#ifndef GAME_RULES_H
#define GAME_RULES_H

namespace rules
{

// ---- Starting out --------------------------------------------------------

constexpr int starting_caps = 800;
constexpr int crew_size = 5;                // you plus four hired hands

// ---- Time -----------------------------------------------------------------

// How long one day on the trail takes on screen, in frames (60 = 1 second).
constexpr int day_length_frames = 40;

// Random wobble in miles traveled each day (plus or minus this many).
constexpr int daily_miles_wobble = 2;

// Chance of a random event on each travel day, in percent.
// Events themselves are written in events/events.txt.
constexpr int event_chance_percent = 20;

// An event can't happen again until this many other events have happened.
constexpr int event_repeat_gap = 3;

// ---- Pace -----------------------------------------------------------------
// miles:        miles per day with 3 or more brahmin
// health_cost:  crew health lost per day
// wagon_wear:   wagon condition lost per day (the wagon starts at 100)
// water:        bottles each crew member drinks per day

struct pace_option
{
    const char* name;
    const char* description;
    int miles;
    int health_cost;
    int wagon_wear;
    int water;
};

constexpr pace_option paces[] = {
    { "Steady", "An easy pace with plenty of breaks. About thirty days to New Vegas.", 16, 0, 1, 1 },
    { "Strenuous", "Push from dawn to dusk. Faster, but the crew and the wagon feel it.", 20, 3, 2, 1 },
    { "Grueling", "March through the heat of the day. Fast, thirsty, and dangerous.", 25, 7, 4, 2 },
};

constexpr int pace_count = sizeof(paces) / sizeof(paces[0]);
constexpr int default_pace = 0;

// ---- Rations --------------------------------------------------------------
// food:         pounds each crew member eats per day
// health_cost:  crew health lost per day

struct ration_option
{
    const char* name;
    const char* description;
    int food;
    int health_cost;
};

constexpr ration_option rations[] = {
    { "Filling", "Three square meals of iguana on a stick. Keeps the crew strong.", 3, 0 },
    { "Meager", "Small meals. The crew grumbles, but it stretches the food.", 2, 2 },
    { "Bare bones", "A few bites of jerky a day. Nobody stays healthy on this for long.", 1, 5 },
};

constexpr int ration_count = sizeof(rations) / sizeof(rations[0]);
constexpr int default_rations = 1;

// ---- Brahmin --------------------------------------------------------------
// Percent of full speed with 0, 1, 2, and 3 or more brahmin.

constexpr int brahmin_speed_percent[] = { 0, 60, 80, 100 };

// ---- Health ---------------------------------------------------------------
// Crew health runs from 0 (everyone dead) to 100.

constexpr int max_health = 100;
constexpr int daily_recovery = 3;           // health gained each day, before costs
constexpr int rest_recovery = 8;            // health gained on a rest day instead
constexpr int starving_cost = 12;           // lost each day with no food
constexpr int dehydration_cost = 18;        // lost each day with no water
constexpr int stimpak_heal = 25;

// Words for crew health, from best to worst, and the lowest health for each.
constexpr int health_good = 80;
constexpr int health_fair = 55;
constexpr int health_poor = 30;

// ---- Score ----------------------------------------------------------------

constexpr int score_per_health = 3;
constexpr int score_per_brahmin = 50;
constexpr int score_per_spare_part = 20;
constexpr int score_per_stimpak = 25;
constexpr int score_target_days = 35;       // each day faster than this...
constexpr int score_per_day_saved = 20;     // ...is worth this many points

}

#endif
