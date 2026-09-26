/*
 * Fallout Caravan Trail
 * An Oregon Trail-style caravan game set in the wasteland.
 * Personal fan project, not for distribution.
 *
 * Phase 1: the ROM boots, shows a title screen, and responds to buttons.
 */

#include "bn_core.h"
#include "bn_color.h"
#include "bn_keypad.h"
#include "bn_vector.h"
#include "bn_sprite_ptr.h"
#include "bn_bg_palettes.h"
#include "bn_sprite_text_generator.h"

#include "pipboy_fonts.h"

namespace
{
    // ------------------------------------------------------------------
    // Screen text. Safe to edit: just keep the quotes around each line.
    // Lines longer than about 30 characters won't fit on the GBA screen.
    // ------------------------------------------------------------------
    constexpr const char* title_line_1 = "FALLOUT";
    constexpr const char* title_line_2 = "CARAVAN TRAIL";
    constexpr const char* title_tagline = "Buy low. Sell high. Don't die.";
    constexpr const char* title_prompt = "PRESS START";
    constexpr const char* title_footer = "Fan project - not for sale";

    constexpr const char* ready_line_1 = "Your brahmin are hitched.";
    constexpr const char* ready_line_2 = "The wasteland awaits...";
    constexpr const char* ready_line_3 = "(The trail opens in Phase 2)";
    constexpr const char* ready_prompt = "B: back to title";

    // Background color: a dark, dusty brown. Each value goes from 0 to 31.
    constexpr bn::color wasteland_dark(3, 2, 1);

    // How many frames (1/60ths of a second) "PRESS START" stays on or off.
    constexpr int blink_frames = 30;

    void title_screen()
    {
        bn::sprite_text_generator bright(fonts::pipboy);
        bn::sprite_text_generator dim(fonts::pipboy_dim);
        bright.set_center_alignment();
        dim.set_center_alignment();

        bn::vector<bn::sprite_ptr, 48> text_sprites;
        bright.generate(0, -52, title_line_1, text_sprites);
        bright.generate(0, -36, title_line_2, text_sprites);
        dim.generate(0, -12, title_tagline, text_sprites);
        dim.generate(0, 64, title_footer, text_sprites);

        bn::vector<bn::sprite_ptr, 8> prompt_sprites;
        bright.generate(0, 28, title_prompt, prompt_sprites);

        int frame = 0;

        while(! bn::keypad::start_pressed())
        {
            ++frame;

            if(frame == blink_frames)
            {
                frame = 0;

                for(bn::sprite_ptr& sprite : prompt_sprites)
                {
                    sprite.set_visible(! sprite.visible());
                }
            }

            bn::core::update();
        }
    }

    void ready_screen()
    {
        bn::sprite_text_generator bright(fonts::pipboy);
        bn::sprite_text_generator dim(fonts::pipboy_dim);
        bright.set_center_alignment();
        dim.set_center_alignment();

        bn::vector<bn::sprite_ptr, 48> text_sprites;
        bright.generate(0, -32, ready_line_1, text_sprites);
        bright.generate(0, -14, ready_line_2, text_sprites);
        dim.generate(0, 12, ready_line_3, text_sprites);
        dim.generate(0, 60, ready_prompt, text_sprites);

        while(! bn::keypad::b_pressed())
        {
            bn::core::update();
        }
    }
}

int main()
{
    bn::core::init();
    bn::bg_palettes::set_transparent_color(wasteland_dark);

    while(true)
    {
        title_screen();
        ready_screen();
    }
}
