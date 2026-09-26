/*
 * The caravan's state (supplies, crew health, position) and what happens
 * to it each day on the trail.
 */

#ifndef CARAVAN_H
#define CARAVAN_H

#include "bn_random.h"

#include "game_rules.h"

enum class outcome
{
    traveling,
    arrived,
    died,
    stranded,
};

struct caravan
{
    int day = 1;
    int miles = 0;
    int next_landmark = 1;          // index into trail::landmarks

    int crew = rules::crew_size;
    int health = rules::max_health;

    int caps = rules::starting_caps;
    int food = 0;                   // pounds
    int water = 0;                  // bottles
    int ammo = 0;
    int stimpaks = 0;
    int radaway = 0;
    int brahmin = 0;
    int spare_parts = 0;
    int wagon = 100;                // condition, 0 to 100

    int pace = rules::default_pace;
    int rations = rules::default_rations;
};

struct day_result
{
    const char* message = nullptr;  // shown on the trail screen, may be empty
    bool stop = false;              // stop traveling so the player notices
    bool reached_landmark = false;
    int landmark = 0;               // which stop was reached, if any
    outcome result = outcome::traveling;
};

// Moves the caravan through one day, either traveling or resting.
day_result advance_day(caravan& state, bn::random& random, bool resting);

// "Good", "Fair", "Poor" or "Very poor".
const char* health_word(int health);

int miles_to_next_landmark(const caravan& state);

#endif
