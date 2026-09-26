/*
 * The journey: the trail screen, its menu, and the endings.
 */

#include "scenes.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "game_text.h"
#include "trail_data.h"
#include "events.h"
#include "crew.h"
#include "save.h"
#include "calendar.h"
#include "sound.h"
#include "travel_scene.h"

namespace scenes
{

namespace
{
    enum menu_option
    {
        menu_continue,
        menu_supplies,
        menu_crew,
        menu_pace_rations,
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

    void draw_status(ui::screen& screen, const caravan& state, const bn::string_view& message)
    {
        screen.print(0, date_text(state.day));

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
        health.append(health_word(crew::average_health(state)));
        screen.print(3, health);
        screen.print(3, label("Wagon ", state.wagon, "%"), ui::align::right);

        ui::line pace("Pace: ");
        pace.append(rules::paces[state.pace].name);
        screen.print(4, pace);

        ui::line rations("Rations: ");
        rations.append(rules::rations[state.rations].name);
        screen.print(4, rations, ui::align::right);

        screen.print(message_row, message, ui::align::center, true);
    }

    void draw_menu(ui::screen& screen, int selected)
    {
        const char* options[] = {
            text::menu_continue, text::menu_supplies, text::menu_crew, text::menu_pace_rations, text::menu_rest
        };

        for(int index = 0; index < menu_count; ++index)
        {
            screen.print(first_menu_row + index, options[index]);
        }

        screen.cursor(first_menu_row + selected);
    }

    void supplies(ui::screen& screen, const caravan& state)
    {
        screen.clear();
        screen.print(0, text::supplies_heading, ui::align::center);

        ui::line crew_count = label("Crew ", crew::living(state));
        crew_count.append(" of ");
        crew_count.append(bn::to_string<4>(crew::count));
        screen.print(1, crew_count);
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
        health.append(health_word(crew::average_health(state)));
        screen.print(7, health, ui::align::center);

        screen.print(10, text::supplies_hint, ui::align::right, true);
        ui::update();

        while(! bn::keypad::b_pressed())
        {
            ui::update();
        }

        screen.clear();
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

    void change_pace_or_rations(ui::screen& screen, caravan& state)
    {
        ui::line pace_description(text::currently);
        pace_description.append(rules::paces[state.pace].name);

        ui::line rations_description(text::currently);
        rations_description.append(rules::rations[state.rations].name);

        const char* options[] = { text::menu_pace, text::menu_rations };
        const char* descriptions[] = { pace_description.c_str(), rations_description.c_str() };
        int choice = screen.choose(text::menu_pace_rations, options, descriptions, 0);

        if(choice == 0)
        {
            change_pace(screen, state);
        }
        else if(choice == 1)
        {
            change_rations(screen, state);
        }
    }

    // A crew member's most pressing problem for their card, or "OK".
    const char* card_condition(const crew_member& member)
    {
        if(! member.alive)
        {
            return text::crew_dead;
        }

        bool conditions[] = {
            member.injured, member.sick, member.dehydrated, member.addicted, member.rads >= rules::rads_mild
        };

        for(int index = 0; index < 5; ++index)
        {
            if(conditions[index])
            {
                return crew::condition_names[index];
            }
        }

        return text::card_ok;
    }

    // The travel screen's text: the HUD over the sky, the next stop, and the crew cards.
    void draw_travel_hud(ui::screen& screen, const caravan& state)
    {
        constexpr int left_x = -66;
        constexpr int right_x = 116;

        ui::line pace(rules::paces[state.pace].name);
        pace.append(" / ");
        pace.append(rules::rations[state.rations].name);
        screen.print_small(left_x, -72, pace);
        screen.print_small(left_x, -63, label("Day ", state.day), ui::align::left, true);

        screen.print_small(right_x, -72, label("Food ", state.food, " lb"), ui::align::right);
        screen.print_small(right_x, -63, label("Water ", state.water), ui::align::right);
        screen.print_small(right_x, -54, label("Caps ", state.caps), ui::align::right);

        ui::line next("Next: ");
        next.append(trail::landmarks[state.next_landmark].name);
        screen.print_small(-114, -44, next);
        screen.print_small(-114, -35, label("", miles_to_next_landmark(state), " miles"), ui::align::left, true);

        for(int member = 0; member < crew::count; ++member)
        {
            const crew_member& person = state.crew[member];
            int x = travel_scene::card_x(member);
            screen.print_small(x, 61, crew::members[member].name, ui::align::center, ! person.alive);
            screen.print_small(x, 71, card_condition(person), ui::align::center, true);
        }

        screen.print_small(right_x, -45, text::traveling_hint, ui::align::right, true);
    }

    // Travels day after day until something needs the player's attention.
    day_result travel_days(ui::screen& screen, caravan& state, bn::random& random)
    {
        day_result result;
        travel_scene scene(state);
        scene.new_day(state, random);
        int frames = 0;
        bool redraw = true;

        while(true)
        {
            if(redraw)
            {
                screen.clear();
                draw_travel_hud(screen, state);
                redraw = false;
            }

            scene.update(frames);
            ui::update();

            if(bn::keypad::a_pressed())
            {
                ui::fade_out();
                screen.clear();
                return result;
            }

            if(++frames == rules::day_length_frames)
            {
                frames = 0;
                result = advance_day(state, random, false);
                save::store(state);
                redraw = true;

                // Minor news shows as a banner while the caravan keeps moving; events,
                // arrivals, deaths, and the end of the journey still stop it
                bool important = result.event >= 0 || result.reached_landmark || result.death ||
                        result.result != outcome::traveling;

                if(! result.message.empty() && ! important)
                {
                    scene.show_banner(result.message, result.icon);
                    result.stop = false;
                }

                if(result.stop)
                {
                    ui::fade_out();
                    screen.clear();
                    return result;
                }

                scene.new_day(state, random);
            }
        }
    }
}

namespace
{
    // Resting: the crew around the campfire for a few seconds, then the day passes.
    day_result rest_at_camp(ui::screen& screen, caravan& state, bn::random& random)
    {
        ui::fade_out();
        screen.hide_panel();
        screen.clear();

        {
            travel_scene scene(state, true);
            scene.new_day(state, random);
            scene.show_banner(text::msg_rested, banner_icon::none);

            for(int frame = 0; frame < rules::rest_scene_frames; ++frame)
            {
                scene.update(0);
                ui::update();

                if(frame > 30 && bn::keypad::a_pressed())
                {
                    break;
                }
            }

            ui::fade_out();
        }

        screen.show_panel();
        return advance_day(state, random, true);
    }

    // Swaps the Pip-Boy panel out for the travel scene and back, with fades.
    day_result travel(ui::screen& screen, caravan& state, bn::random& random)
    {
        ui::fade_out();
        screen.hide_panel();
        screen.clear();
        day_result result = travel_days(screen, state, random);
        screen.show_panel();
        return result;
    }
}

outcome trail(ui::screen& screen, caravan& state, bn::random& random)
{
    int selected = menu_continue;
    message_text message;
    bool redraw = true;
    sound::trail_music();

    while(true)
    {
        if(redraw)
        {
            // Autosave whenever the caravan is stopped at the menu
            save::store(state);

            screen.clear();
            draw_status(screen, state, message);
            draw_menu(screen, selected);
            redraw = false;
        }

        ui::update();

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

        sound::select();
        day_result result;
        redraw = true;
        message.clear();

        switch(selected)
        {

        case menu_continue:
            result = travel(screen, state, random);
            break;

        case menu_supplies:
            supplies(screen, state);
            break;

        case menu_crew:
            crew::crew_screen(screen, state);
            break;

        case menu_pace_rations:
            change_pace_or_rations(screen, state);
            break;

        case menu_rest:
            result = rest_at_camp(screen, state, random);
            break;

        default:
            break;
        }

        message = result.message;
        crew::announce_deaths(screen, state, random);

        if(result.reached_landmark)
        {
            const trail::landmark& landmark = trail::landmarks[result.landmark];

            if(result.result == outcome::arrived)
            {
                sound::stop_music();
                sound::victory();
            }
            else
            {
                sound::arrive();
            }

            screen.show_pages(landmark.name, landmark.arrival);

            if(landmark.settlement && result.result != outcome::arrived)
            {
                town(screen, state, result.landmark, false);
                sound::trail_music();
            }
        }

        if(result.event >= 0)
        {
            run_event(screen, state, random, result.event);
            crew::announce_deaths(screen, state, random);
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
        int survivor_points = 0;
        int health_points = 0;

        for(const crew_member& member : state.crew)
        {
            if(member.alive)
            {
                survivor_points += rules::score_per_survivor;
                health_points += member.health * rules::score_per_health;
            }
        }

        int brahmin_points = state.brahmin * rules::score_per_brahmin;
        int supply_points = state.spare_parts * rules::score_per_spare_part +
                state.stimpaks * rules::score_per_stimpak;
        int speed_points = bn::max(rules::score_target_days - state.day, 0) * rules::score_per_day_saved;
        // Whatever's left in the wagon sells at New Vegas prices
        const trail::landmark& vegas = trail::landmarks[trail::landmark_count - 1];
        int goods_points = 0;

        for(int index = 0; index < market::goods_count; ++index)
        {
            if(vegas.goods[index])
            {
                goods_points += state.goods[index] * crew::barter_sell_price(vegas.goods[index]);
            }
        }

        int total = state.caps + goods_points + survivor_points + health_points + brahmin_points + supply_points +
                speed_points;

        screen.clear();
        screen.print(0, text::score_heading, ui::align::center);
        screen.print(1, label("Days on the trail: ", state.day - 1), ui::align::center, true);

        const char* names[] = {
            "Caps", "Cargo sold in Vegas", "Crew alive", "Crew health", "Brahmin", "Supplies left", "Speed bonus"
        };
        int points[] = {
            state.caps, goods_points, survivor_points, health_points, brahmin_points, supply_points, speed_points
        };

        for(int index = 0; index < 7; ++index)
        {
            screen.print(2 + index, names[index]);
            screen.print(2 + index, bn::to_string<8>(points[index]), ui::align::right);
        }

        screen.print(9, "Final score");
        screen.print(9, bn::to_string<8>(total), ui::align::right);
    }
    else
    {
        sound::stop_music();
        sound::toll();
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
    ui::update();

    while(! bn::keypad::start_pressed())
    {
        ui::update();
    }

    screen.clear();
}

}
