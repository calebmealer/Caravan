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

// The date the caravan leaves Shady Sands. New Vegas begins on October 19, 2281,
// so a thirty-day trip from here arrives just before it.
constexpr int start_year = 2281;
constexpr int start_month = 9;
constexpr int start_day = 15;

// ---- Time -----------------------------------------------------------------

// How long one day on the trail takes on screen, in frames (60 = 1 second).
// The travel scene's sky goes through a full day and night in this time.
constexpr int day_length_frames = 120;

// How long the campfire scene shows when the crew rests (A skips it).
constexpr int rest_scene_frames = 200;

// Chance of weather on each travel day, in percent. Weather is only for looks.
constexpr int dust_chance_california = 10;
constexpr int dust_chance_mojave = 25;
constexpr int heat_chance_mojave = 30;
constexpr int mojave_mile = 300;

// Random wobble in miles traveled each day (plus or minus this many).
constexpr int daily_miles_wobble = 2;

// Chance of a random event on each travel day, in percent.
// Events themselves are written in events/events.txt.
constexpr int event_chance_percent = 25;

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
// Each crew member's health runs from 0 (dead) to 100.

constexpr int max_health = 100;
constexpr int daily_recovery = 3;           // health gained each day, before costs
constexpr int rest_recovery = 8;            // health gained on a rest day instead
constexpr int starving_cost = 12;           // lost each day with no food
constexpr int dehydration_cost = 18;        // lost each day with no water

// Words for health, from best to worst, and the lowest health for each.
constexpr int health_good = 80;
constexpr int health_fair = 55;
constexpr int health_poor = 30;

// ---- Conditions -----------------------------------------------------------
// cost:     health lost per day while someone has the condition
// recover:  chance in percent each day of getting over it (travel / resting)

constexpr int injury_cost = 3;
constexpr int injury_recover = 8;
constexpr int injury_recover_resting = 25;

constexpr int sickness_cost = 4;
constexpr int sickness_recover = 12;
constexpr int sickness_recover_resting = 30;

constexpr int addiction_cost = 2;
constexpr int addiction_recover = 4;
constexpr int addiction_recover_resting = 6;

// Chance each person falls sick on a given day, in tenths of a percent
// (10 = 1%). Added together when several apply.
constexpr int sickness_chance = 6;
constexpr int sickness_chance_bare_bones = 10;
constexpr int sickness_chance_grueling = 10;
constexpr int sickness_chance_dehydrated = 25;

// ---- Radiation ------------------------------------------------------------
// Rads build up from events and never wear off on their own; RadAway
// removes them. Health lost per day at each level of rad sickness:

constexpr int rads_mild = 200;              // rad sick from here...
constexpr int rads_mild_cost = 1;
constexpr int rads_severe = 400;
constexpr int rads_severe_cost = 3;
constexpr int rads_critical = 600;
constexpr int rads_critical_cost = 6;
constexpr int rads_fatal = 1000;            // ...and dead at this many

// ---- Sound ----------------------------------------------------------------
// Volumes in percent. The music and sounds are in audio/.

constexpr int music_volume = 60;
constexpr int sound_volume = 80;

// ---- Towns and trading ----------------------------------------------------

// Selling a trade good gets you this percent of the town's price.
constexpr int sell_percent = 80;

// Crates of trade goods each brahmin can haul.
constexpr int cargo_per_brahmin = 10;

// Caps per point of wagon condition to have it repaired in town.
constexpr int repair_cost = 2;

// Caps per crew member to see a town doctor, and what the doctor does:
// heals this much health and cures injuries and sickness.
constexpr int doctor_cost = 20;
constexpr int doctor_heal = 30;

// ---- S.P.E.C.I.A.L. -------------------------------------------------------
// Stats above or below this count for or against you.

constexpr int special_average = 5;

// Each point of your Charisma above average takes this percent off store
// prices and adds it to what you get for selling (and the reverse below average).
constexpr int charisma_discount = 4;

// Each point of the crew's best Intelligence above average adds this much to
// a Stimpak's healing.
constexpr int intelligence_heal_bonus = 3;

// Each point of someone's Endurance above average lowers their daily chance
// of falling sick by this much (in tenths of a percent, like sickness_chance).
constexpr int endurance_sickness_bonus = 1;

// ---- Medicine -------------------------------------------------------------

constexpr int stimpak_heal = 25;            // also cures injuries
constexpr int radaway_rads = 250;           // rads removed per dose

// ---- Score ----------------------------------------------------------------

constexpr int score_per_survivor = 100;
constexpr int score_per_health = 1;         // per point of health, per survivor
constexpr int score_per_brahmin = 50;
constexpr int score_per_spare_part = 20;
constexpr int score_per_stimpak = 25;
constexpr int score_target_days = 35;       // each day faster than this...
constexpr int score_per_day_saved = 20;     // ...is worth this many points

}

#endif
