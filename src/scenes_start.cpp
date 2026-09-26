/*
 * Title screen, intro, and the starting store.
 */

#include "scenes.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "game_text.h"
#include "store_data.h"
#include "crew.h"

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

void store(ui::screen& screen, caravan& state)
{
    constexpr int first_item_row = 1;
    constexpr int leave_row = first_item_row + store::item_count;
    constexpr int tip_row = leave_row + 1;
    constexpr int amount_x = 44;
    constexpr int cost_x = ui::right_x;

    int selected = 0;
    const char* warning = nullptr;
    bool redraw = true;

    while(true)
    {
        if(redraw)
        {
            screen.clear();
            screen.print(0, text::store_heading);

            ui::line caps_text("Caps ");
            caps_text.append(bn::to_string<8>(state.caps));
            screen.print(0, caps_text, ui::align::right);

            for(int index = 0; index < store::item_count; ++index)
            {
                const store::item& item = store::items[index];
                int row = first_item_row + index;
                int amount = state.*item.stock;
                int spent = amount / item.bundle * crew::barter_price(item.price);

                screen.print(row, item.name);

                ui::line amount_text = bn::to_string<8>(amount);

                if(item.unit[0])
                {
                    amount_text.push_back(' ');
                    amount_text.append(item.unit);
                }

                screen.print_at(amount_x, row, amount_text, ui::align::right, amount == 0);

                ui::line cost_text = bn::to_string<8>(spent);
                cost_text.push_back('c');
                screen.print_at(cost_x, row, cost_text, ui::align::right, true);
            }

            screen.print(leave_row, text::store_leave);
            screen.cursor(first_item_row + selected);

            const char* tip = warning;

            if(! tip)
            {
                tip = selected < store::item_count ? store::items[selected].tip : text::store_leave_tip;
            }

            ui::lines tip_lines;
            screen.wrap(tip, ui::text_width, tip_lines);

            for(int index = 0; index < tip_lines.size() && tip_row + index < ui::rows; ++index)
            {
                screen.print(tip_row + index, tip_lines[index], ui::align::left, true);
            }

            redraw = false;
        }

        bn::core::update();

        int new_selected = ui::move_selection(selected, store::item_count + 1);

        if(new_selected != selected)
        {
            selected = new_selected;
            warning = nullptr;
            redraw = true;
        }

        if(selected < store::item_count)
        {
            const store::item& item = store::items[selected];
            int& amount = state.*item.stock;
            int direction = ui::horizontal_input();

            int price = crew::barter_price(item.price);

            if(direction > 0 && state.caps >= price)
            {
                amount += item.bundle;
                state.caps -= price;
                redraw = true;
            }
            else if(direction < 0 && amount >= item.bundle)
            {
                amount -= item.bundle;
                state.caps += price;
                redraw = true;
            }
        }
        else if(bn::keypad::a_pressed())
        {
            if(state.brahmin > 0)
            {
                screen.clear();
                return;
            }

            warning = text::store_need_brahmin;
            redraw = true;
        }
    }
}

}
