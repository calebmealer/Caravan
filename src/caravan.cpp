#include "caravan.h"

#include "bn_math.h"

#include "game_text.h"
#include "trail_data.h"
#include "events.h"

namespace
{
    int health_level(int health)
    {
        if(health >= rules::health_good)
        {
            return 0;
        }

        if(health >= rules::health_fair)
        {
            return 1;
        }

        if(health >= rules::health_poor)
        {
            return 2;
        }

        return 3;
    }

    int daily_miles(const caravan& state, bn::random& random)
    {
        int brahmin_index = bn::min(state.brahmin, 3);
        int miles = rules::paces[state.pace].miles * rules::brahmin_speed_percent[brahmin_index] / 100;

        if(miles > 0)
        {
            miles += random.get_int(-rules::daily_miles_wobble, rules::daily_miles_wobble + 1);
        }

        return bn::max(miles, 0);
    }
}

bool fix_wagon(caravan& state)
{
    if(state.wagon > 0)
    {
        return false;
    }

    state.wagon = 0;

    if(state.spare_parts == 0)
    {
        return false;
    }

    --state.spare_parts;
    state.wagon = 100;
    return true;
}

outcome check_status(const caravan& state)
{
    if(state.health <= 0)
    {
        return outcome::died;
    }

    if(state.wagon <= 0)
    {
        return outcome::stranded;
    }

    if(state.brahmin <= 0)
    {
        return outcome::no_brahmin;
    }

    return outcome::traveling;
}

const char* health_word(int health)
{
    return text::health_words[health_level(health)];
}

int miles_to_next_landmark(const caravan& state)
{
    return trail::landmarks[state.next_landmark].mile - state.miles;
}

day_result advance_day(caravan& state, bn::random& random, bool resting)
{
    day_result result;
    const rules::pace_option& pace = rules::paces[state.pace];
    const rules::ration_option& rations = rules::rations[state.rations];
    int old_health_level = health_level(state.health);

    // Eating and drinking
    int food_needed = state.crew * rations.food;
    int water_needed = state.crew * (resting ? 1 : pace.water);
    bool starving = state.food < food_needed;
    bool parched = state.water < water_needed;
    bool food_just_ran_out = starving && state.food > 0;
    bool water_just_ran_out = parched && state.water > 0;
    state.food = bn::max(state.food - food_needed, 0);
    state.water = bn::max(state.water - water_needed, 0);

    // Health
    int health_change = -rations.health_cost;

    if(resting)
    {
        health_change += rules::rest_recovery;
        result.message = text::msg_rested;
    }
    else
    {
        health_change += rules::daily_recovery - pace.health_cost;
    }

    if(starving)
    {
        health_change -= rules::starving_cost;
    }

    if(parched)
    {
        health_change -= rules::dehydration_cost;
    }

    state.health = bn::clamp(state.health + health_change, 0, rules::max_health);

    if(health_level(state.health) > old_health_level)
    {
        result.message = text::msg_weaker;
        result.stop = true;
    }

    if(starving)
    {
        result.message = text::msg_no_food;
        result.stop = result.stop || food_just_ran_out;
    }

    if(parched)
    {
        result.message = text::msg_no_water;
        result.stop = result.stop || water_just_ran_out;
    }

    // Moving and wagon wear
    if(! resting)
    {
        state.wagon -= pace.wagon_wear;

        if(fix_wagon(state))
        {
            result.message = text::msg_wagon_fixed;
            result.stop = true;
        }
    }

    if(! resting && check_status(state) == outcome::traveling)
    {
        int miles = bn::min(daily_miles(state, random), miles_to_next_landmark(state));
        state.miles += miles;

        if(miles_to_next_landmark(state) == 0)
        {
            result.reached_landmark = true;
            result.landmark = state.next_landmark;
            result.stop = true;

            if(state.next_landmark == trail::landmark_count - 1)
            {
                result.result = outcome::arrived;
            }
            else
            {
                ++state.next_landmark;
            }
        }
    }

    // Reaching New Vegas on your last legs still counts
    if(state.health == 0 && result.result == outcome::arrived)
    {
        state.health = 1;
    }

    if(result.result != outcome::arrived)
    {
        result.result = check_status(state);
    }

    if(result.result != outcome::traveling)
    {
        result.stop = true;
    }

    // A chance of a random event on an ordinary travel day
    if(! resting && ! result.stop && random.get_int(100) < rules::event_chance_percent)
    {
        result.event = pick_event(state, random);
        result.stop = result.event >= 0;
    }

    ++state.day;
    return result;
}
