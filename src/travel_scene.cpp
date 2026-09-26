#include "travel_scene.h"

#include "bn_color.h"
#include "bn_math.h"
#include "bn_bg_palette_ptr.h"
#include "bn_sprite_palette_ptr.h"

#include "bn_regular_bg_items_bg_sky.h"
#include "bn_regular_bg_items_bg_mid.h"
#include "bn_regular_bg_items_bg_near.h"
#include "bn_regular_bg_items_bg_front.h"
#include "bn_sprite_items_wagon.h"
#include "bn_sprite_items_brahmin.h"
#include "bn_sprite_items_crew.h"
#include "bn_sprite_items_dust.h"
#include "bn_sprite_items_health_bar.h"
#include "bn_sprite_items_sky_icon.h"

#include "crew.h"

namespace
{
    // How fast each layer scrolls, in pixels per frame. Farther layers move slower.
    constexpr bn::fixed sky_speed = 0.08;
    constexpr bn::fixed mid_speed = 0.35;
    constexpr bn::fixed near_speed = 1.1;
    constexpr bn::fixed front_speed = 1.9;

    // Moves a 256x256 background so its top-left corner is the screen's top-left corner
    constexpr int bg_y = 48;

    // Where the caravan stands (sprite centers, measured from the screen's center)
    constexpr int wagon_x = -20;
    constexpr int wagon_y = 14;
    constexpr int brahmin_x[] = { 25, 47, 69 };
    constexpr int brahmin_y[] = { 15, 12, 15 };
    constexpr int crew_x[] = { -100, 92, 44, -80, -60 };    // same order as crew_data.h
    constexpr int crew_y = 21;

    constexpr int health_bar_y = 58;

    // How far each layer has scrolled. Kept between scenes so the scenery picks up
    // where it left off when the caravan starts moving again.
    bn::fixed sky_x;
    bn::fixed mid_x;
    bn::fixed near_x;
    bn::fixed front_x;

    // Sprites with a lower z order are drawn in front
    constexpr int crew_z = 1;
    constexpr int brahmin_z = 2;
    constexpr int wagon_z = 4;

    // The sky through one day: when (percent of the day), the tint color (0-31 each),
    // and how strong the tint is (percent).
    struct sky_key
    {
        int time;
        int red;
        int green;
        int blue;
        int strength;
    };

    constexpr sky_key sky_keys[] = {
        { 0, 2, 3, 10, 55 },        // night
        { 10, 30, 14, 6, 30 },      // sunrise
        { 20, 0, 0, 0, 0 },         // day
        { 62, 0, 0, 0, 0 },
        { 74, 30, 12, 6, 35 },      // sunset
        { 84, 2, 3, 10, 55 },       // night
        { 100, 2, 3, 10, 55 },
    };

    struct tint
    {
        int red = 0;
        int green = 0;
        int blue = 0;
        int strength = 0;
    };

    tint sky_tint(int percent)
    {
        int index = 0;

        while(sky_keys[index + 1].time < percent)
        {
            ++index;
        }

        const sky_key& from = sky_keys[index];
        const sky_key& to = sky_keys[index + 1];
        int span = bn::max(to.time - from.time, 1);
        int progress = percent - from.time;
        tint result;
        result.strength = from.strength + ((to.strength - from.strength) * progress / span);

        // Fading from or to no tint keeps the other end's color instead of blending to black
        const sky_key& color_from = from.strength ? from : to;
        const sky_key& color_to = to.strength ? to : from;
        result.red = color_from.red + ((color_to.red - color_from.red) * progress / span);
        result.green = color_from.green + ((color_to.green - color_from.green) * progress / span);
        result.blue = color_from.blue + ((color_to.blue - color_from.blue) * progress / span);
        return result;
    }

    tint combine(const tint& time, const tint& weather)
    {
        if(weather.strength == 0)
        {
            return time;
        }

        int total = time.strength + weather.strength;
        tint result;
        result.red = ((time.red * time.strength) + (weather.red * weather.strength)) / total;
        result.green = ((time.green * time.strength) + (weather.green * weather.strength)) / total;
        result.blue = ((time.blue * time.strength) + (weather.blue * weather.strength)) / total;
        result.strength = bn::min(time.strength + (weather.strength * (100 - time.strength) / 100), 80);
        return result;
    }

    bn::sprite_ptr make_sprite(const bn::sprite_item& item, int x, int y, int z_order, int bg_priority = 1)
    {
        bn::sprite_ptr sprite = item.create_sprite(x, y);
        sprite.set_bg_priority(bg_priority);
        sprite.set_z_order(z_order);
        return sprite;
    }
}

int travel_scene::card_x(int member)
{
    return -96 + (member * 48);
}

travel_scene::travel_scene(const caravan& state) :
    _sky(bn::regular_bg_items::bg_sky.create_bg(sky_x, bg_y)),
    _mid(bn::regular_bg_items::bg_mid.create_bg(mid_x, bg_y)),
    _near(bn::regular_bg_items::bg_near.create_bg(near_x, bg_y)),
    _front(bn::regular_bg_items::bg_front.create_bg(front_x, bg_y)),
    _wagon(make_sprite(bn::sprite_items::wagon, wagon_x, wagon_y, wagon_z)),
    _sky_icon(make_sprite(bn::sprite_items::sky_icon, -108, -70, 0, 0))
{
    _sky.set_priority(3);
    _mid.set_priority(2);
    _near.set_priority(1);
    _front.set_priority(0);

    for(int member = 0; member < crew::count; ++member)
    {
        _health_bars.push_back(make_sprite(bn::sprite_items::health_bar, card_x(member), health_bar_y, 0, 0));
    }

    for(int puff = 0; puff < 3; ++puff)
    {
        bn::sprite_ptr sprite = make_sprite(bn::sprite_items::dust, wagon_x - 15 - (puff * 7), wagon_y + 13, 0);
        _wheel_dust.push_back(bn::move(sprite));
    }

    _build_caravan(state);
    _update_light(0);
}

void travel_scene::new_day(const caravan& state, bn::random& random)
{
    _weather = weather::clear;
    bool mojave = state.miles >= rules::mojave_mile;
    int roll = random.get_int(100);

    if(roll < (mojave ? rules::dust_chance_mojave : rules::dust_chance_california))
    {
        _weather = weather::dust;
    }
    else if(mojave && random.get_int(100) < rules::heat_chance_mojave)
    {
        _weather = weather::heat;
    }

    _dust.clear();

    if(_weather == weather::dust)
    {
        for(int index = 0; index < _dust.max_size(); ++index)
        {
            _dust.push_back(make_sprite(bn::sprite_items::dust, random.get_int(-120, 120), random.get_int(-70, 30),
                                        0, 0));
        }
    }

    _build_caravan(state);
}

void travel_scene::_build_caravan(const caravan& state)
{
    int brahmin_count = bn::min(state.brahmin, _brahmin.max_size());

    if(_brahmin.size() != brahmin_count)
    {
        _brahmin.clear();

        for(int index = 0; index < brahmin_count; ++index)
        {
            // The middle brahmin walks a little farther back, so it's drawn behind
            _brahmin.push_back(make_sprite(bn::sprite_items::brahmin, brahmin_x[index], brahmin_y[index],
                                           brahmin_z + (index == 1)));
        }
    }

    _crew.clear();
    _crew_members.clear();

    for(int member = 0; member < crew::count; ++member)
    {
        const crew_member& person = state.crew[member];
        bn::sprite_ptr& bar = _health_bars[member];

        if(person.alive)
        {
            _crew.push_back(make_sprite(bn::sprite_items::crew, crew_x[member], crew_y, crew_z));
            _crew.back().set_tiles(bn::sprite_items::crew.tiles_item(), member * 2);
            _crew_members.push_back(member);

            // 15 bar lengths, plus 15 red ones for low health
            int frame = person.health * 14 / rules::max_health;

            if(person.health < rules::health_poor)
            {
                frame += 15;
            }

            bar.set_tiles(bn::sprite_items::health_bar.tiles_item(), frame);
            bar.set_visible(true);
        }
        else
        {
            bar.set_visible(false);
        }
    }
}

void travel_scene::update(int frame_in_day)
{
    ++_frame;

    // Wrap every 256 pixels (the width of the art) so the numbers stay small
    sky_x = (sky_x - sky_speed) % 256;
    mid_x = (mid_x - mid_speed) % 256;
    near_x = (near_x - near_speed) % 256;
    front_x = (front_x - front_speed) % 256;
    _sky.set_x(sky_x);
    _mid.set_x(mid_x);
    _near.set_x(near_x);
    _front.set_x(front_x);

    // Walking and rolling animations
    _wagon.set_tiles(bn::sprite_items::wagon.tiles_item(), (_frame / 6) % 2);

    for(int index = 0; index < _brahmin.size(); ++index)
    {
        _brahmin[index].set_tiles(bn::sprite_items::brahmin.tiles_item(), ((_frame / 8) + index) % 4);
    }

    for(int index = 0; index < _crew.size(); ++index)
    {
        int member = _crew_members[index];
        int step = ((_frame / 10) + member) % 2;
        _crew[index].set_tiles(bn::sprite_items::crew.tiles_item(), (member * 2) + step);
        _crew[index].set_y(crew_y - step);
    }

    // Dust kicked up behind the wheels drifts back and resets
    for(int index = 0; index < _wheel_dust.size(); ++index)
    {
        int age = (_frame + (index * 8)) % 24;
        _wheel_dust[index].set_position(wagon_x - 12 - age, wagon_y + 13 - (age / 6));
        _wheel_dust[index].set_visible(age < 18);
    }

    // Blowing dust in a dust storm
    for(int index = 0; index < _dust.size(); ++index)
    {
        bn::sprite_ptr& mote = _dust[index];
        mote.set_x(mote.x() - (2 + (index % 3)));

        if(mote.x() < -124)
        {
            mote.set_x(124);
        }
    }

    _update_light(frame_in_day);
}

void travel_scene::_update_light(int frame_in_day)
{
    int percent = frame_in_day * 100 / rules::day_length_frames;
    tint weather_tint;

    if(_weather == weather::dust)
    {
        weather_tint = { 23, 19, 13, 30 };
    }
    else if(_weather == weather::heat)
    {
        weather_tint = { 31, 29, 20, 15 };
    }

    tint light = combine(sky_tint(percent), weather_tint);
    bn::color color(light.red, light.green, light.blue);
    bn::fixed strength = bn::fixed(light.strength) / 100;

    for(bn::regular_bg_ptr* layer : { &_sky, &_mid, &_near, &_front })
    {
        bn::bg_palette_ptr palette = layer->palette();
        palette.set_fade(color, strength);
    }

    bn::sprite_palette_ptr caravan_palette = _wagon.palette();
    caravan_palette.set_fade(color, strength);

    // The sun and moon icon
    int icon = 0;

    if(percent < 6 || percent >= 80)
    {
        icon = 2;
    }
    else if(percent < 18 || percent >= 66)
    {
        icon = 1;
    }

    _sky_icon.set_tiles(bn::sprite_items::sky_icon.tiles_item(), icon);
}
