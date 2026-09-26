/*
 * The animated scene shown while the caravan travels: three background layers
 * scrolling at different speeds, the wagon, brahmin, and crew walking, the sky
 * changing through the day, and the weather.
 *
 * The art is in graphics/: bg_sky, bg_mid, bg_near, bg_front (the four layers, back
 * to front), wagon, brahmin, crew, dust, landmarks, sun_moon, star, clouds,
 * health_bar, and sky_icon.
 */

#ifndef TRAVEL_SCENE_H
#define TRAVEL_SCENE_H

#include "bn_fixed.h"
#include "bn_random.h"
#include "bn_vector.h"
#include "bn_optional.h"
#include "bn_sprite_ptr.h"
#include "bn_regular_bg_ptr.h"

#include "caravan.h"

class travel_scene
{

public:
    // `title` is for the title screen: no HUD pieces and always clear weather.
    explicit travel_scene(const caravan& state, bool title = false);

    // Where each crew member's card sits along the bottom of the screen.
    static int card_x(int member);

    // Call at the start of each travel day: picks the weather and updates who's walking.
    void new_day(const caravan& state, bn::random& random);

    // Call once per frame. frame_in_day runs from 0 to rules::day_length_frames - 1.
    void update(int frame_in_day);

private:
    enum class weather
    {
        clear,
        dust,
        heat,
    };

    bn::regular_bg_ptr _sky;
    bn::regular_bg_ptr _mid;
    bn::regular_bg_ptr _near;
    bn::regular_bg_ptr _front;
    bn::sprite_ptr _wagon;
    bn::sprite_ptr _sky_icon;
    bn::vector<bn::sprite_ptr, 3> _brahmin;
    bn::vector<bn::sprite_ptr, crew::count> _crew;
    bn::vector<int, crew::count> _crew_members;
    bn::vector<bn::sprite_ptr, crew::count> _health_bars;
    bn::vector<bn::sprite_ptr, 8> _dust;
    bn::vector<bn::sprite_ptr, 3> _wheel_dust;
    bn::sprite_ptr _sun;
    bn::sprite_ptr _moon;
    bn::vector<bn::sprite_ptr, 16> _stars;
    bn::vector<bn::sprite_ptr, 4> _clouds;
    bn::optional<bn::sprite_ptr> _landmark_top;
    bn::optional<bn::sprite_ptr> _landmark_bottom;
    int _landmark = 0;              // the next stop
    int _miles_left = 0;            // to the next stop, at the start of the day
    int _daily_miles = 0;           // roughly how far the caravan goes in a day
    weather _weather = weather::clear;
    bool _title = false;
    int _frame = 0;

    void _build_caravan(const caravan& state);
    void _update_light(int frame_in_day);
    void _update_sky(int frame_in_day, int night_strength);
    void _update_landmark(int frame_in_day);
};

#endif
