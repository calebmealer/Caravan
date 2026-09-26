/*
 * Towns: the town menu, the supply store, trading, repairs, and the doctor.
 */

#include "scenes.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "crew.h"
#include "sound.h"
#include "game_text.h"
#include "store_data.h"
#include "trail_data.h"

namespace scenes
{

namespace
{
    using long_text = bn::string<128>;

    int cargo_capacity(const caravan& state)
    {
        return state.brahmin * rules::cargo_per_brahmin;
    }

    int cargo_used(const caravan& state)
    {
        int result = 0;

        for(int crates : state.goods)
        {
            result += crates;
        }

        return result;
    }

    int supply_price(const store::item& item, int percent)
    {
        return crew::barter_price((item.price * percent + 50) / 100);
    }

    void print_wrapped(ui::screen& screen, int first_row, const bn::string_view& text)
    {
        ui::lines lines;
        screen.wrap(text, ui::text_width, lines);

        for(int index = 0; index < lines.size() && first_row + index < ui::rows; ++index)
        {
            screen.print(first_row + index, lines[index], ui::align::left, true);
        }
    }

    void print_caps(ui::screen& screen, const caravan& state)
    {
        ui::line caps_text("Caps ");
        caps_text.append(bn::to_string<8>(state.caps));
        screen.print(0, caps_text, ui::align::right);
    }

    void supplies(ui::screen& screen, caravan& state, int percent)
    {
        constexpr int first_item_row = 1;
        constexpr int leave_row = first_item_row + store::item_count;
        constexpr int tip_row = leave_row + 1;
        constexpr int amount_x = 44;
        constexpr int price_x = ui::right_x;

        int bought[store::item_count] = {};
        int selected = 0;
        bool redraw = true;

        while(true)
        {
            if(redraw)
            {
                screen.clear();
                screen.print(0, text::store_heading);
                print_caps(screen, state);

                for(int index = 0; index < store::item_count; ++index)
                {
                    const store::item& item = store::items[index];
                    int row = first_item_row + index;
                    int amount = state.*item.stock;

                    screen.print(row, item.name);

                    ui::line amount_text = bn::to_string<8>(amount);

                    if(item.unit[0])
                    {
                        amount_text.push_back(' ');
                        amount_text.append(item.unit);
                    }

                    screen.print_at(amount_x, row, amount_text, ui::align::right, amount == 0);

                    // Price per purchase, e.g. "10c" for a bag of food
                    ui::line price_text = bn::to_string<8>(supply_price(item, percent));
                    price_text.push_back('c');
                    screen.print_at(price_x, row, price_text, ui::align::right, true);
                }

                screen.print(leave_row, text::store_leave);
                screen.cursor(first_item_row + selected);
                print_wrapped(screen, tip_row,
                              selected < store::item_count ? store::items[selected].tip : text::store_leave_tip);
                redraw = false;
            }

            ui::update();

            int new_selected = ui::move_selection(selected, store::item_count + 1);

            if(new_selected != selected)
            {
                selected = new_selected;
                redraw = true;
            }

            if(selected < store::item_count)
            {
                const store::item& item = store::items[selected];
                int& amount = state.*item.stock;
                int price = supply_price(item, percent);
                int direction = ui::horizontal_input();

                if(direction > 0 && state.caps >= price)
                {
                    amount += item.bundle;
                    bought[selected] += item.bundle;
                    state.caps -= price;
                    sound::caps();
                    redraw = true;
                }
                else if(direction < 0 && bought[selected] >= item.bundle)
                {
                    // Only things bought on this visit can go back
                    amount -= item.bundle;
                    bought[selected] -= item.bundle;
                    state.caps += price;
                    sound::caps();
                    redraw = true;
                }
            }
            else if(bn::keypad::a_pressed())
            {
                screen.clear();
                return;
            }

            if(bn::keypad::b_pressed())
            {
                screen.clear();
                return;
            }
        }
    }

    void trade(ui::screen& screen, caravan& state, const trail::landmark& town)
    {
        constexpr int header_row = 1;
        constexpr int first_good_row = 2;
        constexpr int leave_row = first_good_row + market::goods_count;
        constexpr int cargo_row = leave_row + 1;
        constexpr int tip_row = cargo_row + 1;
        constexpr int have_x = 22;
        constexpr int buy_x = 72;
        constexpr int sell_x = ui::right_x;

        int selected = 0;
        const char* warning = nullptr;
        bool redraw = true;

        while(true)
        {
            if(redraw)
            {
                screen.clear();
                screen.print(0, text::trade_heading);
                print_caps(screen, state);
                screen.print(header_row, text::trade_columns, ui::align::right, true);

                ui::line cargo("Cargo ");
                cargo.append(bn::to_string<8>(cargo_used(state)));
                cargo.push_back('/');
                cargo.append(bn::to_string<8>(cargo_capacity(state)));
                screen.print(header_row, cargo, ui::align::left, true);

                for(int index = 0; index < market::goods_count; ++index)
                {
                    int row = first_good_row + index;
                    int price = town.goods[index];
                    screen.print(row, market::goods[index].name, ui::align::left, price == 0);
                    screen.print_at(have_x, row, bn::to_string<8>(state.goods[index]), ui::align::right,
                                    state.goods[index] == 0);

                    if(price)
                    {
                        screen.print_at(buy_x, row, bn::to_string<8>(crew::barter_price(price)), ui::align::right);
                        screen.print_at(sell_x, row, bn::to_string<8>(crew::barter_sell_price(price)),
                                        ui::align::right);
                    }
                    else
                    {
                        screen.print_at(buy_x, row, "-", ui::align::right, true);
                        screen.print_at(sell_x, row, "-", ui::align::right, true);
                    }
                }

                screen.print(leave_row, text::store_leave);
                screen.cursor(first_good_row + selected);

                screen.print(cargo_row, text::trade_controls, ui::align::center, true);

                const char* tip = warning;

                if(! tip)
                {
                    tip = selected < market::goods_count ? market::goods[selected].description : text::town_leave_tip;
                }

                print_wrapped(screen, tip_row, tip);
                redraw = false;
            }

            ui::update();

            int new_selected = ui::move_selection(selected, market::goods_count + 1);

            if(new_selected != selected)
            {
                selected = new_selected;
                warning = nullptr;
                redraw = true;
            }

            if(selected < market::goods_count)
            {
                int price = town.goods[selected];
                int direction = ui::horizontal_input();

                if(direction && ! price)
                {
                    warning = text::trade_not_here;
                    redraw = true;
                }
                else if(direction > 0)
                {
                    int cost = crew::barter_price(price);

                    if(cargo_used(state) >= cargo_capacity(state))
                    {
                        warning = text::trade_full;
                    }
                    else if(state.caps < cost)
                    {
                        warning = text::town_cant_afford;
                    }
                    else
                    {
                        ++state.goods[selected];
                        state.caps -= cost;
                        sound::caps();
                        warning = nullptr;
                    }

                    redraw = true;
                }
                else if(direction < 0 && state.goods[selected] > 0)
                {
                    --state.goods[selected];
                    state.caps += crew::barter_sell_price(price);
                    sound::caps();
                    warning = nullptr;
                    redraw = true;
                }
            }
            else if(bn::keypad::a_pressed())
            {
                screen.clear();
                return;
            }

            if(bn::keypad::b_pressed())
            {
                screen.clear();
                return;
            }
        }
    }

    const char* repair(caravan& state)
    {
        int points = 100 - state.wagon;

        if(points == 0)
        {
            return text::town_repair_none;
        }

        // Fix as much as you can afford
        points = bn::min(points, state.caps / rules::repair_cost);

        if(points == 0)
        {
            return text::town_cant_afford;
        }

        state.wagon += points;
        state.caps -= points * rules::repair_cost;
        sound::caps();
        return text::town_repair_done;
    }

    const char* doctor(caravan& state)
    {
        bool needed = false;

        for(const crew_member& member : state.crew)
        {
            if(member.alive && (member.health < rules::max_health || member.injured || member.sick))
            {
                needed = true;
            }
        }

        if(! needed)
        {
            return text::town_doctor_none;
        }

        int cost = crew::living(state) * rules::doctor_cost;

        if(state.caps < cost)
        {
            return text::town_cant_afford;
        }

        state.caps -= cost;
        sound::caps();

        for(crew_member& member : state.crew)
        {
            if(member.alive)
            {
                member.injured = false;
                member.sick = false;
                crew::change_health(member, rules::doctor_heal, member.cause);
            }
        }

        return text::town_doctor_done;
    }

    void append_number(long_text& output, int number, const char* suffix)
    {
        output.append(bn::to_string<8>(number));
        output.append(suffix);
    }
}

void town(ui::screen& screen, caravan& state, int landmark, bool starting)
{
    enum option
    {
        option_supplies,
        option_trade,
        option_repair,
        option_doctor,
        option_leave,
    };

    const trail::landmark& place = trail::landmarks[landmark];
    int selected = 0;
    sound::title_music();
    ui::fade_out();

    while(true)
    {
        long_text supplies_tip(text::town_supplies_tip);
        append_number(supplies_tip, place.supplies, "%.");

        long_text trade_tip(text::town_trade_tip);
        append_number(trade_tip, cargo_used(state), " of ");
        append_number(trade_tip, cargo_capacity(state), ".");

        long_text repair_tip(text::town_repair_tip);
        append_number(repair_tip, state.wagon, text::town_repair_cost);
        append_number(repair_tip, (100 - state.wagon) * rules::repair_cost, text::caps_suffix);

        long_text doctor_tip(text::town_doctor_tip);
        append_number(doctor_tip, crew::living(state) * rules::doctor_cost, text::caps_suffix);

        // At the start there's nothing to repair or heal, so those are left out
        const char* options[5];
        const char* descriptions[5];
        int actions[5];
        int count = 0;

        auto add = [&](int action, const char* label, const char* description)
        {
            actions[count] = action;
            options[count] = label;
            descriptions[count] = description;
            ++count;
        };

        add(option_supplies, text::town_supplies, supplies_tip.c_str());
        add(option_trade, text::town_trade, trade_tip.c_str());

        if(! starting)
        {
            add(option_repair, text::town_repair, repair_tip.c_str());
            add(option_doctor, text::town_doctor, doctor_tip.c_str());
        }

        add(option_leave, starting ? text::town_start : text::town_leave,
            starting ? text::town_start_tip : text::town_leave_tip);

        int choice = screen.choose(place.name, bn::span<const char* const>(options, count),
                                   bn::span<const char* const>(descriptions, count), selected);

        if(choice < 0)
        {
            continue;
        }

        selected = choice;

        switch(actions[choice])
        {

        case option_supplies:
            supplies(screen, state, place.supplies);
            break;

        case option_trade:
            trade(screen, state, place);
            break;

        case option_repair:
            screen.show_pages(place.name, repair(state));
            break;

        case option_doctor:
            screen.show_pages(place.name, doctor(state));
            break;

        default:
            if(state.brahmin > 0)
            {
                return;
            }

            screen.show_pages(place.name, text::town_need_brahmin);
            break;
        }
    }
}

}
