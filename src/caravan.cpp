#include "caravan.h"

#include "bn_math.h"

#include "game_text.h"
#include "trail_data.h"
#include "events.h"
#include "crew.h"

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
    if(! state.crew[0].alive || crew::living(state) == 0)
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
    int old_health_level = health_level(crew::average_health(state));

    // Eating and drinking
    int mouths = crew::living(state);
    int food_needed = mouths * rations.food;
    int water_needed = mouths * (resting ? 1 : pace.water);
    bool starving = state.food < food_needed;
    bool parched = state.water < water_needed;
    bool food_just_ran_out = starving && state.food > 0;
    bool water_just_ran_out = parched && state.water > 0;
    state.food = bn::max(state.food - food_needed, 0);
    state.water = bn::max(state.water - water_needed, 0);

    if(resting)
    {
        result.message = text::msg_rested;
    }

    // Everyone's health, one by one
    banner_icon health_icon = banner_icon::none;
    message_text health_message = crew::daily_health(state, random, resting, starving, parched, health_icon);

    if(health_level(crew::average_health(state)) > old_health_level)
    {
        result.message = text::msg_weaker;
        result.icon = banner_icon::weak;
        result.stop = true;
    }

    if(starving)
    {
        result.message = text::msg_no_food;
        result.icon = banner_icon::food;
        result.stop = result.stop || food_just_ran_out;
    }

    if(parched)
    {
        result.message = text::msg_no_water;
        result.icon = banner_icon::water;
        result.stop = result.stop || water_just_ran_out;
    }

    if(! health_message.empty())
    {
        result.message = health_message;
        result.icon = health_icon;
        result.stop = true;
    }

    for(const crew_member& member : state.crew)
    {
        if(member.just_died)
        {
            result.death = true;
            result.stop = true;
        }
    }

    // Moving and wagon wear
    if(! resting)
    {
        state.wagon -= pace.wagon_wear;

        if(fix_wagon(state))
        {
            result.message = text::msg_wagon_fixed;
            result.icon = banner_icon::wagon;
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

    if(result.result == outcome::arrived)
    {
        // Reaching New Vegas on your last legs still counts
        crew_member& you = state.crew[0];

        if(you.just_died)
        {
            you.alive = true;
            you.just_died = false;
            you.health = 1;
        }
    }
    else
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
