/*
 * Fallout Caravan Trail
 * An Oregon Trail-style caravan game set in the wasteland.
 * Personal fan project, not for distribution.
 */

#include "bn_core.h"
#include "bn_color.h"
#include "bn_random.h"
#include "bn_bg_palettes.h"

#include "scenes.h"

int main()
{
    bn::core::init();

    // Background color: a dark, dusty brown. Each value goes from 0 to 31.
    bn::bg_palettes::set_transparent_color(bn::color(3, 2, 1));

    ui::screen screen;
    bn::random random;

    while(true)
    {
        scenes::title(screen, random);
        scenes::intro(screen);

        caravan state;
        scenes::traits(screen, state);
        scenes::town(screen, state, 0, true);

        outcome result = scenes::trail(screen, state, random);
        scenes::ending(screen, state, result);
    }
}
