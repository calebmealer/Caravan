#include "events.h"

#include "bn_core.h"
#include "bn_keypad.h"

#include "caravan.h"
#include "crew.h"
#include "sound.h"
#include "game_text.h"
#include "trail_data.h"
#include "ui.h"

namespace
{
    using event_text = bn::string<1024>;
    using summary_text = bn::string<256>;

    int* supply(caravan& state, events::stat which)
    {
        switch(which)
        {

        case events::stat::caps:
            return &state.caps;

        case events::stat::food:
            return &state.food;

        case events::stat::water:
            return &state.water;

        case events::stat::ammo:
            return &state.ammo;

        case events::stat::stimpaks:
            return &state.stimpaks;

        case events::stat::radaway:
            return &state.radaway;

        case events::stat::brahmin:
            return &state.brahmin;

        case events::stat::parts:
            return &state.spare_parts;

        case events::stat::wagon:
            return &state.wagon;

        default:
            return nullptr;
        }
    }

    bool is_special(events::stat which)
    {
        return int(which) >= int(events::stat::strength);
    }

    int special_index(events::stat which)
    {
        return int(which) - int(events::stat::strength);
    }

    int amount_of(const caravan& state, events::stat which)
    {
        if(is_special(which))
        {
            int stat = special_index(which);
            return crew::members[crew::best_at(state, stat)].special[stat];
        }

        int* stock = supply(const_cast<caravan&>(state), which);
        return stock ? *stock : 0;
    }

    bool has_needs(const caravan& state, bn::span<const events::amount> needs)
    {
        for(const events::amount& need : needs)
        {
            if(amount_of(state, need.which) < need.value)
            {
                return false;
            }
        }

        return true;
    }

    // "You need 20 ammo and 60 caps", or "Nobody has Charisma 7"
    ui::line needs_text(bn::span<const events::amount> needs)
    {
        for(const events::amount& need : needs)
        {
            if(is_special(need.which))
            {
                ui::line result(text::event_needs_special);
                result.append(crew::special_names[special_index(need.which)]);
                result.push_back(' ');
                result.append(bn::to_string<4>(need.value));
                return result;
            }
        }

        ui::line result(text::event_needs);
        bool first = true;

        for(const events::amount& need : needs)
        {
            if(! first)
            {
                result.append(text::event_needs_and);
            }

            int stat_index = int(need.which);
            result.append(bn::to_string<8>(need.value));
            result.push_back(' ');
            result.append(need.value == 1 ? text::need_names_one[stat_index] : text::need_names[stat_index]);
            first = false;
        }

        return result;
    }

    void add_summary_item(summary_text& summary, const bn::string_view& item)
    {
        // One change per line, so a number never wraps away from its name
        if(! summary.empty())
        {
            summary.push_back('\n');
        }

        summary.append(item);
    }

    void add_change(summary_text& summary, events::stat which, int change)
    {
        if(change == 0)
        {
            return;
        }

        ui::line item(text::effect_names[int(which)]);
        item.append(change > 0 ? " +" : " ");
        item.append(bn::to_string<8>(change));
        add_summary_item(summary, item);
    }

    // Applies an outcome's effects and describes what changed, e.g. "Ammo -20".
    void apply_effects(caravan& state, bn::random& random, bn::span<const events::amount> effects, int victim,
                       summary_text& summary)
    {
        crew_member& victim_member = state.crew[victim];
        const char* victim_name = crew::members[victim].name;

        int days_lost = 0;
        int miles_change = 0;

        for(const events::amount& effect : effects)
        {
            if(effect.which == events::stat::days)
            {
                days_lost += effect.value;
            }
            else if(effect.which == events::stat::miles)
            {
                miles_change += effect.value;
            }
            else if(effect.which == events::stat::health)
            {
                for(crew_member& member : state.crew)
                {
                    crew::change_health(member, effect.value, death_cause::violence);
                }

                add_change(summary, effect.which, effect.value);
            }
            else if(effect.which == events::stat::hurt)
            {
                crew::change_health(victim_member, effect.value, death_cause::violence);

                ui::line item(victim_name);
                item.append(": ");
                add_summary_item(summary, item);
                summary.append(text::effect_names[int(effect.which)]);
                summary.append(effect.value > 0 ? " +" : " ");
                summary.append(bn::to_string<8>(effect.value));
            }
            else if(effect.which == events::stat::rads)
            {
                for(crew_member& member : state.crew)
                {
                    crew::add_rads(member, effect.value);
                }

                add_change(summary, effect.which, effect.value);
            }
            else if(effect.which == events::stat::injured || effect.which == events::stat::sick ||
                    effect.which == events::stat::addicted)
            {
                const char* line = crew::now_injured;
                victim_member.injured = victim_member.injured || effect.which == events::stat::injured;

                if(effect.which == events::stat::sick)
                {
                    victim_member.sick = true;
                    line = crew::now_sick;
                }
                else if(effect.which == events::stat::addicted)
                {
                    victim_member.addicted = true;
                    line = crew::now_addicted;
                }

                if(victim_member.alive)
                {
                    ui::line item;
                    crew::append_with_name(item, line, victim_name);
                    add_summary_item(summary, item);
                }
            }
            else if(int* stock = supply(state, effect.which))
            {
                int limit = effect.which == events::stat::wagon ? 100 : 99999;
                int old_value = *stock;
                *stock = bn::clamp(old_value + effect.value, 0, limit);
                add_change(summary, effect.which, *stock - old_value);
            }
        }

        if(fix_wagon(state))
        {
            add_summary_item(summary, text::msg_wagon_fixed);
        }

        if(miles_change)
        {
            // Stay between the last stop and the next one
            int old_miles = state.miles;
            int min_miles = trail::landmarks[state.next_landmark - 1].mile;
            int max_miles = trail::landmarks[state.next_landmark].mile - 1;
            state.miles = bn::clamp(state.miles + miles_change, min_miles, bn::max(max_miles, min_miles));
            add_change(summary, events::stat::miles, state.miles - old_miles);
        }

        if(days_lost)
        {
            for(int day = 0; day < days_lost && check_status(state) == outcome::traveling; ++day)
            {
                advance_day(state, random, true);
            }

            if(days_lost == 1)
            {
                add_summary_item(summary, text::event_day_lost);
            }
            else
            {
                ui::line item = bn::to_string<8>(days_lost);
                item.append(text::event_days_lost);
                add_summary_item(summary, item);
            }
        }
    }

    // Picks what happens. Stat-check outcomes come first and happen automatically if anyone
    // in the crew passes; `victim` becomes whoever passed.
    const events::outcome& roll_outcome(const caravan& state, const events::choice& choice, bn::random& random,
                                        int& victim)
    {
        for(const events::outcome& outcome : choice.outcomes)
        {
            if(outcome.check_value > 0 && amount_of(state, outcome.check_stat) >= outcome.check_value)
            {
                victim = crew::best_at(state, special_index(outcome.check_stat));
                return outcome;
            }
        }

        int roll = random.get_int(100);

        for(const events::outcome& outcome : choice.outcomes)
        {
            if(outcome.chance == 0)
            {
                continue;
            }

            if(roll < outcome.chance)
            {
                return outcome;
            }

            roll -= outcome.chance;
        }

        return choice.outcomes[choice.outcomes.size() - 1];
    }

    // Shows the scene and the choices. Returns the chosen choice.
    const events::choice& choose(ui::screen& screen, caravan& state, const events::event& event,
                                 const bn::string_view& scene)
    {
        constexpr int first_scene_row = 2;
        int choice_count = event.choices.size();
        int first_choice_row = ui::rows - choice_count;
        int note_row = first_choice_row - 1;
        int last_scene_row = note_row - 1;

        ui::lines scene_lines;
        screen.wrap(scene, ui::text_width, scene_lines);

        // If the scene is too long to share the screen with the choices, show it on its own first
        bool scene_fits = scene_lines.size() <= last_scene_row - first_scene_row + 1;

        if(! scene_fits)
        {
            screen.show_pages(event.title, scene);
        }

        int selected = 0;
        bool redraw = true;

        while(true)
        {
            const events::choice& selected_choice = event.choices[selected];
            bool available = has_needs(state, selected_choice.needs);

            if(redraw)
            {
                screen.clear();
                screen.print(0, event.title, ui::align::center);

                if(scene_fits)
                {
                    for(int index = 0; index < scene_lines.size(); ++index)
                    {
                        screen.print(first_scene_row + index, scene_lines[index]);
                    }
                }
                else
                {
                    screen.print(first_scene_row, text::event_prompt);
                }

                for(int index = 0; index < choice_count; ++index)
                {
                    const events::choice& choice = event.choices[index];
                    screen.print(first_choice_row + index, choice.label, ui::align::left,
                                 ! has_needs(state, choice.needs));
                }

                screen.cursor(first_choice_row + selected);

                if(! available)
                {
                    screen.print(note_row, needs_text(selected_choice.needs), ui::align::left, true);
                }

                redraw = false;
            }

            bn::core::update();

            int new_selected = ui::move_selection(selected, choice_count);

            if(new_selected != selected)
            {
                selected = new_selected;
                redraw = true;
            }
            else if(bn::keypad::a_pressed() && available)
            {
                screen.clear();
                return selected_choice;
            }
        }
    }
}

int pick_event(const caravan& state, bn::random& random)
{
    int eligible[events::count];
    int total_weight = 0;

    for(int index = 0; index < events::count; ++index)
    {
        const events::event& event = events::all[index];
        bool fits = state.miles >= event.min_mile && state.miles <= event.max_mile &&
                ! (event.once && state.event_seen[index]) && state.event_gap[index] == 0 &&
                (! event.wild || state.wild_wasteland) && has_needs(state, event.needs);

        for(int memory : event.after)
        {
            fits = fits && state.memories[memory];
        }

        for(int memory : event.unless)
        {
            fits = fits && ! state.memories[memory];
        }
        eligible[index] = fits ? event.weight : 0;
        total_weight += eligible[index];
    }

    if(total_weight == 0)
    {
        return -1;
    }

    int roll = random.get_int(total_weight);

    for(int index = 0; index < events::count; ++index)
    {
        if(roll < eligible[index])
        {
            return index;
        }

        roll -= eligible[index];
    }

    return -1;
}

void run_event(ui::screen& screen, caravan& state, bn::random& random, int index)
{
    const events::event& event = events::all[index];

    // Keep this event from coming right back
    for(int& gap : state.event_gap)
    {
        if(gap > 0)
        {
            --gap;
        }
    }

    state.event_seen[index] = true;
    state.event_gap[index] = rules::event_repeat_gap;
    sound::alert();

    // The crew member this event happens to, if it names anyone with {name}
    int victim = crew::pick_victim(state, random);
    const char* victim_name = crew::members[victim].name;

    static event_text scene;
    scene.clear();
    crew::append_with_name(scene, event.scene, victim_name);

    static event_text body;
    body.clear();

    const events::choice* choice = &event.choices[0];
    bool has_choices = event.choices.size() > 1 || choice->label[0];

    if(has_choices)
    {
        choice = &choose(screen, state, event, scene);

        // A stat check names whoever passed it
        for(const events::amount& need : choice->needs)
        {
            if(is_special(need.which))
            {
                victim = crew::best_at(state, special_index(need.which));
                victim_name = crew::members[victim].name;
            }
        }
    }
    else
    {
        body.append(scene);
        body.append("\n\n");
    }

    const events::outcome& outcome = roll_outcome(state, *choice, random, victim);
    victim_name = crew::members[victim].name;
    crew::append_with_name(body, outcome.text, victim_name);

    for(int memory : outcome.sets)
    {
        state.memories[memory] = true;
    }

    summary_text summary;
    apply_effects(state, random, outcome.effects, victim, summary);

    // Gunfire if bullets were spent, the Geiger counter if anyone took rads
    for(const events::amount& effect : outcome.effects)
    {
        if(effect.which == events::stat::ammo && effect.value < 0)
        {
            sound::gunshot();
            break;
        }

        if(effect.which == events::stat::rads && effect.value > 0)
        {
            sound::geiger();
            break;
        }
    }

    if(! summary.empty())
    {
        body.append("\n\n");
        body.append(summary);
    }

    screen.show_pages(event.title, body);
}
