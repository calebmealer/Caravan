/*
 * The journey: the trail screen, its menu, and the endings.
 */

#include "scenes.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "game_text.h"
#include "trail_data.h"
#include "events.h"

namespace scenes
{

namespace
{
    enum menu_option
    {
        menu_continue,
        menu_supplies,
        menu_pace,
        menu_rations,
        menu_rest,
        menu_count,
    };

    constexpr int message_row = 5;
    constexpr int first_menu_row = 6;

    template<typename Text>
    ui::line label(const char* name, const Text& value, const char* unit = "")
    {
        ui::line result(name);
        result.append(bn::to_string<16>(value));
        result.append(unit);
        return result;
    }

    void draw_status(ui::screen& screen, const caravan& state, const char* message)
    {
        screen.print(0, label("Day ", state.day));

        ui::line progress = bn::to_string<8>(state.miles);
        progress.append(" of ");
        progress.append(bn::to_string<8>(trail::length));
        progress.append(" mi");
        screen.print(0, progress, ui::align::right, true);

        ui::line next("Next: ");
        next.append(trail::landmarks[state.next_landmark].name);
        screen.print(1, next);
        screen.print(1, label("", miles_to_next_landmark(state), " mi"), ui::align::right);

        screen.print(2, label("Food ", state.food, " lb"));
        screen.print(2, label("Water ", state.water), ui::align::right);

        ui::line health("Health: ");
        health.append(health_word(state.health));
        screen.print(3, health);
        screen.print(3, label("Wagon ", state.wagon, "%"), ui::align::right);

        ui::line pace("Pace: ");
        pace.append(rules::paces[state.pace].name);
        screen.print(4, pace);

        ui::line rations("Rations: ");
        rations.append(rules::rations[state.rations].name);
        screen.print(4, rations, ui::align::right);

        if(message)
        {
            screen.print(message_row, message, ui::align::center, true);
        }
    }

    void draw_menu(ui::screen& screen, int selected)
    {
        const char* options[] = {
            text::menu_continue, text::menu_supplies, text::menu_pace, text::menu_rations, text::menu_rest
        };

        for(int index = 0; index < menu_count; ++index)
        {
            screen.print(first_menu_row + index, options[index]);
        }

        screen.cursor(first_menu_row + selected);
    }

    void supplies(ui::screen& screen, caravan& state)
    {
        const char* message = nullptr;
        bool redraw = true;

        while(true)
        {
            if(redraw)
            {
                screen.clear();
                screen.print(0, text::supplies_heading, ui::align::center);

                screen.print(1, label("Crew ", state.crew));
                screen.print(1, label("Caps ", state.caps), ui::align::right);
                screen.print(2, label("Food ", state.food, " lb"));
                screen.print(2, label("Water ", state.water, " btl"), ui::align::right);
                screen.print(3, label("Brahmin ", state.brahmin));
                screen.print(3, label("Wagon ", state.wagon, "%"), ui::align::right);
                screen.print(4, label("Spare parts ", state.spare_parts));
                screen.print(4, label("Ammo ", state.ammo), ui::align::right);
                screen.print(5, label("Stimpaks ", state.stimpaks));
                screen.print(5, label("RadAway ", state.radaway), ui::align::right);

                ui::line health("Crew health: ");
                health.append(health_word(state.health));
                screen.print(7, health, ui::align::center);

                if(message)
                {
                    screen.print(8, message, ui::align::center, true);
                }

                screen.print(10, text::supplies_hint, ui::align::right, true);
                redraw = false;
            }

            bn::core::update();

            if(bn::keypad::a_pressed())
            {
                if(state.stimpaks > 0)
                {
                    --state.stimpaks;
                    state.health = bn::min(state.health + rules::stimpak_heal, rules::max_health);
                    message = text::msg_stimpak_used;
                }
                else
                {
                    message = text::msg_no_stimpaks;
                }

                redraw = true;
            }

            if(bn::keypad::b_pressed())
            {
                screen.clear();
                return;
            }
        }
    }

    void change_pace(ui::screen& screen, caravan& state)
    {
        const char* names[rules::pace_count];
        const char* descriptions[rules::pace_count];

        for(int index = 0; index < rules::pace_count; ++index)
        {
            names[index] = rules::paces[index].name;
            descriptions[index] = rules::paces[index].description;
        }

        int choice = screen.choose(text::menu_pace, names, descriptions, state.pace);

        if(choice >= 0)
        {
            state.pace = choice;
        }
    }

    void change_rations(ui::screen& screen, caravan& state)
    {
        const char* names[rules::ration_count];
        const char* descriptions[rules::ration_count];

        for(int index = 0; index < rules::ration_count; ++index)
        {
            names[index] = rules::rations[index].name;
            descriptions[index] = rules::rations[index].description;
        }

        int choice = screen.choose(text::menu_rations, names, descriptions, state.rations);

        if(choice >= 0)
        {
            state.rations = choice;
        }
    }

    // Travels day after day until something needs the player's attention.
    day_result travel(ui::screen& screen, caravan& state, bn::random& random)
    {
        day_result result;
        const char* message = nullptr;
        int frames = 0;
        bool redraw = true;

        while(true)
        {
            if(redraw)
            {
                screen.clear();
                draw_status(screen, state, message);
                screen.print(8, text::traveling, ui::align::center);
                screen.print(10, text::traveling_hint, ui::align::right, true);
                redraw = false;
            }

            bn::core::update();

            if(bn::keypad::a_pressed())
            {
                return result;
            }

            if(++frames == rules::day_length_frames)
            {
                frames = 0;
                result = advance_day(state, random, false);
                message = result.message;
                redraw = true;

                if(result.stop)
                {
                    screen.clear();
                    return result;
                }
            }
        }
    }
}

outcome trail(ui::screen& screen, caravan& state, bn::random& random)
{
    int selected = menu_continue;
    const char* message = nullptr;
    bool redraw = true;

    while(true)
    {
        if(redraw)
        {
            screen.clear();
            draw_status(screen, state, message);
            draw_menu(screen, selected);
            redraw = false;
        }

        bn::core::update();

        int new_selected = ui::move_selection(selected, menu_count);

        if(new_selected != selected)
        {
            selected = new_selected;
            redraw = true;
        }

        if(! bn::keypad::a_pressed())
        {
            continue;
        }

        day_result result;
        redraw = true;
        message = nullptr;

        switch(selected)
        {

        case menu_continue:
            result = travel(screen, state, random);
            break;

        case menu_supplies:
            supplies(screen, state);
            break;

        case menu_pace:
            change_pace(screen, state);
            break;

        case menu_rations:
            change_rations(screen, state);
            break;

        case menu_rest:
            result = advance_day(state, random, true);
            break;

        default:
            break;
        }

        message = result.message;

        if(result.reached_landmark)
        {
            const trail::landmark& landmark = trail::landmarks[result.landmark];
            screen.show_pages(landmark.name, landmark.arrival);
        }

        if(result.event >= 0)
        {
            run_event(screen, state, random, result.event);
        }

        outcome status = result.result == outcome::arrived ? outcome::arrived : check_status(state);

        if(status != outcome::traveling)
        {
            screen.clear();
            return status;
        }
    }
}

void ending(ui::screen& screen, const caravan& state, outcome result)
{
    if(result == outcome::arrived)
    {
        int health_points = state.health * rules::score_per_health;
        int brahmin_points = state.brahmin * rules::score_per_brahmin;
        int supply_points = state.spare_parts * rules::score_per_spare_part +
                state.stimpaks * rules::score_per_stimpak;
        int speed_points = bn::max(rules::score_target_days - state.day, 0) * rules::score_per_day_saved;
        int total = state.caps + health_points + brahmin_points + supply_points + speed_points;

        screen.clear();
        screen.print(0, text::score_heading, ui::align::center);
        screen.print(2, label("Days on the trail: ", state.day - 1), ui::align::center, true);

        const char* names[] = { "Caps", "Crew health", "Brahmin", "Supplies left", "Speed bonus" };
        int points[] = { state.caps, health_points, brahmin_points, supply_points, speed_points };

        for(int index = 0; index < 5; ++index)
        {
            screen.print(3 + index, names[index]);
            screen.print(3 + index, bn::to_string<8>(points[index]), ui::align::right);
        }

        screen.print(8, "Final score");
        screen.print(8, bn::to_string<8>(total), ui::align::right);
    }
    else
    {
        const text::page* page_pointer = &text::died;

        if(result == outcome::stranded)
        {
            page_pointer = &text::stranded;
        }
        else if(result == outcome::no_brahmin)
        {
            page_pointer = &text::no_brahmin;
        }

        const text::page& page = *page_pointer;
        screen.show_pages(page.heading, page.body);

        ui::line where = label("Day ", state.day - 1);
        where.append(", mile ");
        where.append(bn::to_string<8>(state.miles));

        screen.clear();
        screen.print(3, page.heading, ui::align::center);
        screen.print(5, where, ui::align::center, true);
        screen.print(6, "on the road to New Vegas", ui::align::center, true);
    }

    screen.print(10, text::play_again, ui::align::right, true);
    bn::core::update();

    while(! bn::keypad::start_pressed())
    {
        bn::core::update();
    }

    screen.clear();
}

}
