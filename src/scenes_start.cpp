/*
 * Title screen and intro.
 */

#include "scenes.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "game_text.h"

namespace scenes
{

void title(ui::screen& screen, bn::random& random)
{
    // How many frames (1/60ths of a second) "PRESS START" stays on or off.
    constexpr int blink_frames = 30;

    int frame = 0;
    bool prompt_visible = true;
    bool redraw = true;

    while(true)
    {
        if(redraw)
        {
            screen.clear();
            screen.print(1, text::title_line_1, ui::align::center);
            screen.print(2, text::title_line_2, ui::align::center);
            screen.print(4, text::title_tagline, ui::align::center, true);

            if(prompt_visible)
            {
                screen.print(7, text::title_prompt, ui::align::center);
            }

            screen.print(10, text::title_footer, ui::align::center, true);
            redraw = false;
        }

        bn::core::update();

        // Keeps each playthrough's random events different
        random.update();

        if(bn::keypad::start_pressed())
        {
            screen.clear();
            return;
        }

        if(++frame == blink_frames)
        {
            frame = 0;
            prompt_visible = ! prompt_visible;
            redraw = true;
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
