/*
 * Title screen and intro.
 */

#include "scenes.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "game_text.h"
#include "sound.h"
#include "trail_data.h"
#include "travel_scene.h"
#include "bn_sprite_items_logo.h"

namespace scenes
{

bool title(ui::screen& screen, bn::random& random, bool can_continue)
{
    // The title scene: the caravan at golden hour, New Vegas on the horizon
    caravan scenery;
    scenery.brahmin = 3;
    scenery.next_landmark = trail::landmark_count - 1;
    scenery.miles = trail::length - 22;

    sound::title_music();
    travel_scene scene(scenery, true);
    scene.new_day(scenery, random);
    constexpr int golden_hour = rules::day_length_frames * 70 / 100;

    // The logo is 6 by 2 sprites of 32x32, with its top-left corner here
    constexpr int logo_left = -96;
    constexpr int logo_top = -76;
    bn::vector<bn::sprite_ptr, 12> logo;

    for(int index = 0; index < 12; ++index)
    {
        int x = logo_left + ((index % 6) * 32) + 16;
        int y = logo_top + ((index / 6) * 32) + 16;
        bn::sprite_ptr piece = bn::sprite_items::logo.create_sprite(x, y, index);
        piece.set_bg_priority(0);
        logo.push_back(bn::move(piece));
    }

    const char* options[] = { text::title_continue, text::title_new };
    int first_option = can_continue ? 0 : 1;
    int selected = first_option;
    bool redraw = true;

    while(true)
    {
        if(redraw)
        {
            screen.clear();

            for(int option = first_option; option < 2; ++option)
            {
                int y = 36 + ((option - first_option) * 14);
                screen.print_small(0, y, options[option], ui::align::center, option != selected);
            }

            if(selected >= first_option)
            {
                ui::line arrow_left("> ");
                screen.print_small(-60, 36 + ((selected - first_option) * 14), arrow_left, ui::align::left);
            }

            screen.print_small(0, 72, text::title_footer, ui::align::center, true);
            redraw = false;
        }

        scene.update(golden_hour);
        bn::core::update();

        // Keeps each playthrough's random events different
        random.update();

        if(can_continue && ui::vertical_input())
        {
            sound::blip();
            selected = selected == 0 ? 1 : 0;
            redraw = true;
        }

        if(bn::keypad::a_pressed() || bn::keypad::start_pressed())
        {
            sound::select();
            screen.clear();
            return selected == 0;
        }
    }
}

void intro(ui::screen& screen)
{
    for(const text::page& page : text::intro)
    {
        screen.show_pages(page.heading, page.body);
    }
}

void traits(ui::screen& screen, caravan& state)
{
    const char* options[] = { text::trait_wild, text::trait_none };
    const char* descriptions[] = { text::trait_wild_description, text::trait_none_description };
    int choice = -1;

    while(choice < 0)
    {
        choice = screen.choose(text::traits_heading, options, descriptions, 1);
    }

    state.wild_wasteland = choice == 0;
}

}
