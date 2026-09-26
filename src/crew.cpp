#include "crew.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "game_text.h"
#include "ui.h"
#include "sound.h"

namespace crew
{

namespace
{
    const char* death_text(death_cause cause)
    {
        switch(cause)
        {

        case death_cause::starvation:
            return died_starvation;

        case death_cause::thirst:
            return died_thirst;

        case death_cause::wounds:
            return died_wounds;

        case death_cause::sickness:
            return died_sickness;

        case death_cause::radiation:
            return died_radiation;

        case death_cause::withdrawal:
            return died_withdrawal;

        case death_cause::violence:
            return died_violence;

        default:
            return died_exhaustion;
        }
    }

    int rads_cost(int rads)
    {
        if(rads >= rules::rads_critical)
        {
            return rules::rads_critical_cost;
        }

        if(rads >= rules::rads_severe)
        {
            return rules::rads_severe_cost;
        }

        if(rads >= rules::rads_mild)
        {
            return rules::rads_mild_cost;
        }

        return 0;
    }

    bool roll(bn::random& random, int percent)
    {
        return random.get_int(100) < percent;
    }

    // Adds up a day's health costs, remembering the biggest as the likely cause of death.
    class daily_costs
    {

    public:
        void add(int amount, death_cause cause)
        {
            total += amount;

            if(amount > biggest)
            {
                biggest = amount;
                biggest_cause = cause;
            }
        }

        int total = 0;
        int biggest = 0;
        death_cause biggest_cause = death_cause::exhaustion;
    };

    void conditions_text(const crew_member& member, ui::line& output)
    {
        bool conditions[] = {
            member.injured, member.sick, member.dehydrated, member.addicted, member.rads >= rules::rads_mild
        };

        for(int index = 0; index < 5; ++index)
        {
            if(conditions[index])
            {
                if(! output.empty())
                {
                    output.append(", ");
                }

                output.append(condition_names[index]);
            }
        }

        if(output.empty())
        {
            output.append(healthy);
        }
    }

    void treat(ui::screen& screen, caravan& state, int index, message_text& message)
    {
        crew_member& member = state.crew[index];
        const char* name = members[index].name;

        ui::line stimpak_description(text::treat_you_have);
        stimpak_description.append(bn::to_string<8>(state.stimpaks));
        stimpak_description.append(text::treat_stimpak_description);

        ui::line radaway_description(text::treat_you_have);
        radaway_description.append(bn::to_string<8>(state.radaway));
        radaway_description.append(text::treat_radaway_description);

        const char* options[] = { text::treat_stimpak, text::treat_radaway };
        const char* descriptions[] = { stimpak_description.c_str(), radaway_description.c_str() };
        int choice = screen.choose(name, options, descriptions, 0);
        message.clear();

        if(choice == 0)
        {
            if(member.health == rules::max_health && ! member.injured)
            {
                append_with_name(message, text::msg_stimpak_not_needed, name);
            }
            else if(state.stimpaks > 0)
            {
                --state.stimpaks;
                member.injured = false;
                change_health(member, stimpak_heal(state), member.cause);
                append_with_name(message, text::msg_stimpak_used, name);
            }
            else
            {
                message.append(text::msg_no_stimpaks);
            }
        }
        else if(choice == 1)
        {
            if(member.rads == 0)
            {
                append_with_name(message, text::msg_radaway_not_needed, name);
            }
            else if(state.radaway > 0)
            {
                --state.radaway;
                member.rads = bn::max(member.rads - rules::radaway_rads, 0);

                if(member.rads < rules::rads_mild)
                {
                    member.rad_warned = false;
                }

                append_with_name(message, text::msg_radaway_used, name);
            }
            else
            {
                message.append(text::msg_no_radaway);
            }
        }
    }
}

int living(const caravan& state)
{
    int result = 0;

    for(const crew_member& member : state.crew)
    {
        result += member.alive;
    }

    return result;
}

int average_health(const caravan& state)
{
    int total = 0;
    int living_count = 0;

    for(const crew_member& member : state.crew)
    {
        if(member.alive)
        {
            total += member.health;
            ++living_count;
        }
    }

    return living_count ? total / living_count : 0;
}

int best_at(const caravan& state, int stat)
{
    int best = -1;

    for(int index = count - 1; index >= 0; --index)
    {
        if(state.crew[index].alive &&
                (best < 0 || members[index].special[stat] > members[best].special[stat]))
        {
            best = index;
        }
    }

    return bn::max(best, 0);
}

int stimpak_heal(const caravan& state)
{
    int intelligence = members[best_at(state, special_stat::intelligence)].special[special_stat::intelligence];
    int bonus = (intelligence - rules::special_average) * rules::intelligence_heal_bonus;
    return bn::max(rules::stimpak_heal + bonus, 1);
}

int barter_price(int price)
{
    int charisma = members[0].special[special_stat::charisma];
    int percent = 100 - ((charisma - rules::special_average) * rules::charisma_discount);
    return bn::max((price * percent + 50) / 100, 1);
}

int barter_sell_price(int price)
{
    int charisma = members[0].special[special_stat::charisma];
    int percent = rules::sell_percent + ((charisma - rules::special_average) * rules::charisma_discount);
    int result = (price * percent + 50) / 100;

    // Never worth more than buying it back, or caps could be made from nothing
    return bn::max(bn::min(result, barter_price(price) - 1), 1);
}

int pick_victim(const caravan& state, bn::random& random)
{
    int hands[crew::count];
    int hands_count = 0;

    for(int index = 1; index < count; ++index)
    {
        if(state.crew[index].alive)
        {
            hands[hands_count] = index;
            ++hands_count;
        }
    }

    return hands_count ? hands[random.get_int(hands_count)] : 0;
}

void change_health(crew_member& member, int amount, death_cause cause)
{
    if(! member.alive)
    {
        return;
    }

    member.health = bn::clamp(member.health + amount, 0, rules::max_health);

    if(member.health == 0)
    {
        member.alive = false;
        member.just_died = true;
        member.cause = cause;
    }
}

void add_rads(crew_member& member, int amount)
{
    if(! member.alive)
    {
        return;
    }

    member.rads = bn::max(member.rads + amount, 0);

    if(member.rads >= rules::rads_fatal)
    {
        change_health(member, -member.health, death_cause::radiation);
    }
}

void append_with_name(bn::istring& output, const bn::string_view& text, const bn::string_view& name)
{
    constexpr bn::string_view tag = "{name}";
    int index = 0;
    int size = text.size();

    while(index < size)
    {
        if(text.substr(index, tag.size()) == tag)
        {
            output.append(name);
            index += tag.size();
        }
        else if(! output.full())
        {
            output.push_back(text[index]);
            ++index;
        }
        else
        {
            return;
        }
    }
}

message_text daily_health(caravan& state, bn::random& random, bool resting, bool starving, bool parched,
                          banner_icon& icon)
{
    const rules::pace_option& pace = rules::paces[state.pace];
    const rules::ration_option& rations = rules::rations[state.rations];
    message_text message;

    for(int index = 0; index < count; ++index)
    {
        crew_member& member = state.crew[index];

        if(! member.alive)
        {
            continue;
        }

        daily_costs costs;
        int recovery = resting ? rules::rest_recovery : rules::daily_recovery;
        costs.add(rations.health_cost + (resting ? 0 : pace.health_cost), death_cause::exhaustion);

        if(starving)
        {
            costs.add(rules::starving_cost, death_cause::starvation);
        }

        member.dehydrated = parched;

        if(parched)
        {
            costs.add(rules::dehydration_cost, death_cause::thirst);
        }

        if(member.injured)
        {
            costs.add(rules::injury_cost, death_cause::wounds);
            member.injured = ! roll(random, resting ? rules::injury_recover_resting : rules::injury_recover);
        }

        if(member.sick)
        {
            costs.add(rules::sickness_cost, death_cause::sickness);
            member.sick = ! roll(random, resting ? rules::sickness_recover_resting : rules::sickness_recover);
        }
        else
        {
            int endurance = members[index].special[special_stat::endurance];
            int chance = rules::sickness_chance -
                    ((endurance - rules::special_average) * rules::endurance_sickness_bonus);

            if(state.rations == rules::ration_count - 1)
            {
                chance += rules::sickness_chance_bare_bones;
            }

            if(! resting && state.pace == rules::pace_count - 1)
            {
                chance += rules::sickness_chance_grueling;
            }

            if(parched)
            {
                chance += rules::sickness_chance_dehydrated;
            }

            if(random.get_int(1000) < chance)
            {
                member.sick = true;

                if(message.empty())
                {
                    append_with_name(message, fell_sick, members[index].name);
                    icon = banner_icon::skull;
                }
            }
        }

        if(member.addicted)
        {
            costs.add(rules::addiction_cost, death_cause::withdrawal);
            member.addicted = ! roll(random, resting ? rules::addiction_recover_resting :
                                                        rules::addiction_recover);
        }

        costs.add(rads_cost(member.rads), death_cause::radiation);

        if(member.rads >= rules::rads_mild && ! member.rad_warned)
        {
            member.rad_warned = true;

            if(message.empty())
            {
                append_with_name(message, got_rad_sick, members[index].name);
                icon = banner_icon::radiation;
            }
        }

        change_health(member, recovery - costs.total, costs.biggest_cause);
    }

    return message;
}

void announce_deaths(ui::screen& screen, caravan& state, bn::random& random)
{
    static bn::string<256> body;

    for(int index = 0; index < count; ++index)
    {
        crew_member& member = state.crew[index];

        if(! member.just_died)
        {
            continue;
        }

        member.just_died = false;

        // Your own death is covered by the ending
        if(index == 0)
        {
            continue;
        }

        body.clear();
        append_with_name(body, death_text(member.cause), members[index].name);
        body.append("\n\n");
        append_with_name(body, burials[random.get_int(burial_count)], members[index].name);
        sound::toll();
        screen.show_pages(death_heading, body);
    }
}

void crew_screen(ui::screen& screen, caravan& state)
{
    constexpr int first_member_row = 1;
    constexpr int special_row = first_member_row + count;
    constexpr int description_row = special_row + 1;
    constexpr int conditions_row = 9;

    int selected = 0;
    message_text message;
    bool redraw = true;

    while(true)
    {
        const crew_member& chosen = state.crew[selected];

        if(redraw)
        {
            screen.clear();
            screen.print(0, text::crew_heading, ui::align::center);

            for(int index = 0; index < count; ++index)
            {
                const crew_member& member = state.crew[index];
                int row = first_member_row + index;
                screen.print(row, members[index].name, ui::align::left, ! member.alive);
                screen.print(row, member.alive ? health_word(member.health) : text::crew_dead, ui::align::right,
                             ! member.alive);
            }

            screen.cursor(first_member_row + selected);

            // "S5 P9 E5 C3 I5 A8 L6"
            ui::line special;

            for(int stat = 0; stat < 7; ++stat)
            {
                if(stat)
                {
                    special.push_back(' ');
                }

                special.append(special_letters[stat]);
                special.append(bn::to_string<4>(members[selected].special[stat]));
            }

            screen.print(special_row, special, ui::align::left, true);

            if(chosen.alive && chosen.rads > 0)
            {
                ui::line rads("Rads ");
                rads.append(bn::to_string<8>(chosen.rads));
                screen.print(special_row, rads, ui::align::right, true);
            }

            if(message.empty())
            {
                ui::lines description_lines;
                screen.wrap(members[selected].description, ui::text_width, description_lines);

                for(int index = 0; index < description_lines.size() && description_row + index < conditions_row;
                    ++index)
                {
                    screen.print(description_row + index, description_lines[index], ui::align::left, true);
                }
            }
            else
            {
                screen.print(description_row, message, ui::align::center);
            }

            if(chosen.alive)
            {
                ui::line conditions;
                conditions_text(chosen, conditions);
                screen.print(conditions_row, conditions);
            }

            screen.print(10, chosen.alive ? text::crew_hint : text::crew_hint_dead, ui::align::right, true);
            redraw = false;
        }

        ui::update();

        int new_selected = ui::move_selection(selected, count);

        if(new_selected != selected)
        {
            selected = new_selected;
            message.clear();
            redraw = true;
        }
        else if(bn::keypad::a_pressed() && chosen.alive)
        {
            treat(screen, state, selected, message);
            redraw = true;
        }
        else if(bn::keypad::b_pressed())
        {
            screen.clear();
            return;
        }
    }
}

}
