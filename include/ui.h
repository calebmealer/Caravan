/*
 * Screen helpers: drawing text in rows, word wrapping, and menus.
 *
 * The screen is split into 11 text rows (0 at the top, 10 at the bottom).
 */

#ifndef UI_H
#define UI_H

#include "bn_span.h"
#include "bn_string.h"
#include "bn_vector.h"
#include "bn_sprite_ptr.h"
#include "bn_optional.h"
#include "bn_regular_bg_ptr.h"
#include "bn_sprite_ptr.h"
#include "bn_optional.h"
#include "bn_regular_bg_ptr.h"
#include "bn_string_view.h"
#include "bn_sprite_text_generator.h"

namespace ui
{

constexpr int rows = 11;
constexpr int left_x = -108;        // where left-aligned text starts
constexpr int right_x = 112;        // where right-aligned text ends
constexpr int cursor_x = -118;
constexpr int text_width = 218;     // widest a line of text can be (inside the frame)

enum class align
{
    left,
    center,
    right,
};

using line = bn::string<64>;
using lines = bn::vector<line, 32>;

class screen
{

public:
    screen();

    void clear();

    // Draws text on a row. Dim text is a darker green.
    void print(int row, const bn::string_view& text, align alignment = align::left, bool dim = false);
    void print_at(int x, int row, const bn::string_view& text, align alignment, bool dim = false);

    void cursor(int row);

    // Small text at any position, for the travel screen. x and y are measured
    // from the center of the screen, like sprite positions.
    void print_small(int x, int y, const bn::string_view& text, align alignment = align::left, bool dim = false);

    // Splits text into lines that fit within the given width.
    void wrap(const bn::string_view& text, int width, lines& output) const;

    // Shows a heading and a body of text, split into pages. A moves on.
    void show_pages(const bn::string_view& heading, const bn::string_view& body);

    // The framed Pip-Boy screen behind menus and text. The travel scene needs every
    // background layer, so the panel is hidden while it's up.
    void show_panel();
    void hide_panel();

    // Shows a list of options with a description of the highlighted one.
    // Returns the chosen option, or -1 if the player pressed B.
    int choose(const bn::string_view& heading, bn::span<const char* const> options,
               bn::span<const char* const> descriptions, int selected);

private:
    bn::sprite_text_generator _bright;
    bn::sprite_text_generator _dim;
    bn::sprite_text_generator _small;
    bn::sprite_text_generator _small_dim;

    void _generate(bn::sprite_text_generator& generator, int x, int y, const bn::string_view& text,
                   align alignment);
    bn::vector<bn::sprite_ptr, 128> _sprites;
    bn::optional<bn::regular_bg_ptr> _panel;
};

// Use this instead of bn::core::update() everywhere: it also runs screen fades.
void update();

// Fades the screen to black. The next screen fades back in by itself as update() runs.
void fade_out();

// Up/down with auto-repeat when held. Returns -1, 0 or 1.
int vertical_input();

// Left/right with auto-repeat when held. Returns -1, 0 or 1.
int horizontal_input();

// Moves a menu selection up or down, wrapping around.
int move_selection(int selected, int count);

}

#endif
