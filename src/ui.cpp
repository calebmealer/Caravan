#include "ui.h"

#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_bg_palettes.h"
#include "bn_sprite_palettes.h"
#include "bn_regular_bg_items_bg_panel.h"

#include "pipboy_fonts.h"
#include "pipboy_small_fonts.h"
#include "game_text.h"
#include "sound.h"

namespace ui
{

namespace
{
    constexpr int first_row_y = -70;
    constexpr int row_height = 14;

    // Held keys repeat after this many frames, then every few frames.
    constexpr int repeat_delay = 18;
    constexpr int repeat_rate = 4;

    int row_y(int row)
    {
        return first_row_y + (row * row_height);
    }

    int repeat_direction(bn::keypad::key_type minus_key, bn::keypad::key_type plus_key, int& held_frames)
    {
        int direction = 0;

        if(bn::keypad::held(minus_key))
        {
            direction = -1;
        }
        else if(bn::keypad::held(plus_key))
        {
            direction = 1;
        }

        if(! direction)
        {
            held_frames = 0;
            return 0;
        }

        ++held_frames;

        if(held_frames == 1)
        {
            return direction;
        }

        if(held_frames > repeat_delay && (held_frames - repeat_delay) % repeat_rate == 0)
        {
            return direction;
        }

        return 0;
    }

    int vertical_held_frames = 0;
    int horizontal_held_frames = 0;

    constexpr int fade_frames = 8;
    int fade_in_left = 0;

    void set_fade(int step)
    {
        bn::fixed intensity = bn::fixed(step) / fade_frames;
        bn::bg_palettes::set_fade(bn::color(0, 0, 0), intensity);
        bn::sprite_palettes::set_fade(bn::color(0, 0, 0), intensity);
    }
}

void update()
{
    if(fade_in_left > 0)
    {
        --fade_in_left;
        set_fade(fade_in_left);
    }

    bn::core::update();
}

void fade_out()
{
    for(int step = 1; step <= fade_frames; ++step)
    {
        set_fade(step);
        bn::core::update();
    }

    fade_in_left = fade_frames;
}

void screen::show_panel()
{
    if(! _panel)
    {
        // Lines the 256x256 image's top-left corner up with the screen's
        _panel = bn::regular_bg_items::bg_panel.create_bg(8, 48);
        _panel->set_priority(3);
    }
}

void screen::hide_panel()
{
    _panel.reset();
}

screen::screen() :
    _bright(fonts::pipboy),
    _dim(fonts::pipboy_dim),
    _small(fonts::pipboy_small),
    _small_dim(fonts::pipboy_small_dim)
{
}

void screen::clear()
{
    _sprites.clear();
}

void screen::print(int row, const bn::string_view& text, align alignment, bool dim)
{
    int x = left_x;

    if(alignment == align::center)
    {
        x = 0;
    }
    else if(alignment == align::right)
    {
        x = right_x;
    }

    print_at(x, row, text, alignment, dim);
}

void screen::print_at(int x, int row, const bn::string_view& text, align alignment, bool dim)
{
    if(text.empty())
    {
        return;
    }

    _generate(dim ? _dim : _bright, x, row_y(row), text, alignment);
}

void screen::print_small(int x, int y, const bn::string_view& text, align alignment, bool dim)
{
    if(! text.empty())
    {
        _generate(dim ? _small_dim : _small, x, y, text, alignment);
    }
}

void screen::_generate(bn::sprite_text_generator& generator, int x, int y, const bn::string_view& text,
                       align alignment)
{
    int first_new_sprite = _sprites.size();

    switch(alignment)
    {

    case align::left:
        generator.set_left_alignment();
        break;

    case align::center:
        generator.set_center_alignment();
        break;

    case align::right:
        generator.set_right_alignment();
        break;

    default:
        break;
    }

    generator.generate(x, y, text, _sprites);

    // Text always goes in front of every background layer
    for(int index = first_new_sprite; index < _sprites.size(); ++index)
    {
        _sprites[index].set_bg_priority(0);
    }
}

void screen::cursor(int row)
{
    print_at(cursor_x, row, ">", align::left);
}

void screen::wrap(const bn::string_view& text, int width, lines& output) const
{
    line current;
    int size = text.size();
    int word_start = 0;

    for(int index = 0; index <= size; ++index)
    {
        bool at_end = index == size;
        char character = at_end ? ' ' : text[index];

        if(character != ' ' && character != '\n')
        {
            continue;
        }

        bn::string_view word = text.substr(word_start, index - word_start);
        word_start = index + 1;

        if(! word.empty())
        {
            line candidate = current;

            if(! candidate.empty())
            {
                candidate.push_back(' ');
            }

            if(candidate.size() + word.size() > candidate.max_size() ||
                    (! current.empty() && _bright.width(candidate + word) > width))
            {
                output.push_back(current);
                current = word;
            }
            else
            {
                current = candidate + word;
            }
        }

        if(character == '\n' || at_end)
        {
            if(character == '\n' || ! current.empty())
            {
                output.push_back(current);
            }

            current.clear();
        }

        if(output.full())
        {
            return;
        }
    }
}

void screen::show_pages(const bn::string_view& heading, const bn::string_view& body)
{
    constexpr int first_body_row = 2;
    constexpr int last_body_row = 9;

    lines body_lines;
    wrap(body, text_width, body_lines);

    int first_line = 0;

    while(first_line < body_lines.size())
    {
        // Don't start a page with a blank line
        while(first_line < body_lines.size() && body_lines[first_line].empty() && first_line > 0)
        {
            ++first_line;
        }

        clear();
        print(0, heading, align::center);

        int row = first_body_row;

        while(row <= last_body_row && first_line < body_lines.size())
        {
            // Move a paragraph to the next page if it won't fit on this one
            bool starts_paragraph = ! body_lines[first_line].empty() &&
                    (first_line == 0 || body_lines[first_line - 1].empty());

            if(starts_paragraph && row > first_body_row)
            {
                int paragraph_end = first_line;

                while(paragraph_end < body_lines.size() && ! body_lines[paragraph_end].empty())
                {
                    ++paragraph_end;
                }

                if(row + (paragraph_end - first_line) - 1 > last_body_row)
                {
                    break;
                }
            }

            print(row, body_lines[first_line]);
            ++row;
            ++first_line;
        }

        print(10, "A: continue", align::right, true);

        ui::update();

        while(! bn::keypad::a_pressed())
        {
            ui::update();
        }

        sound::blip();
    }

    clear();
}

int screen::choose(const bn::string_view& heading, bn::span<const char* const> options,
                   bn::span<const char* const> descriptions, int selected)
{
    constexpr int first_option_row = 2;
    int count = options.size();
    bool redraw = true;

    while(true)
    {
        if(redraw)
        {
            clear();
            print(0, heading, align::center);

            for(int index = 0; index < count; ++index)
            {
                print(first_option_row + index, options[index]);
            }

            cursor(first_option_row + selected);

            lines description_lines;
            wrap(descriptions[selected], text_width, description_lines);

            int row = first_option_row + count + 1;

            for(const line& description_line : description_lines)
            {
                if(row < 10)
                {
                    print(row, description_line, align::left, true);
                    ++row;
                }
            }

            print(10, text::choose_hint, align::right, true);
            redraw = false;
        }

        ui::update();

        int new_selected = move_selection(selected, count);

        if(new_selected != selected)
        {
            selected = new_selected;
            redraw = true;
        }

        if(bn::keypad::a_pressed())
        {
            sound::select();
            clear();
            return selected;
        }

        if(bn::keypad::b_pressed())
        {
            clear();
            return -1;
        }
    }
}

int vertical_input()
{
    return repeat_direction(bn::keypad::key_type::UP, bn::keypad::key_type::DOWN, vertical_held_frames);
}

int horizontal_input()
{
    return repeat_direction(bn::keypad::key_type::LEFT, bn::keypad::key_type::RIGHT, horizontal_held_frames);
}

int move_selection(int selected, int count)
{
    int direction = vertical_input();

    if(! direction)
    {
        return selected;
    }

    sound::blip();
    return (selected + direction + count) % count;
}

}
