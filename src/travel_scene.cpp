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
#include "bn_sprite_items_landmarks.h"
#include "bn_sprite_items_sun_moon.h"
#include "bn_sprite_items_star.h"
#include "bn_sprite_items_clouds.h"
#include "bn_sprite_items_calendar.h"
#include "bn_sprite_items_calendar_digits.h"
#include "bn_sprite_items_portraits.h"
#include "bn_sprite_items_banner.h"
#include "bn_sprite_items_banner_icons.h"
#include "bn_sprite_items_bubble.h"
#include "bn_sprite_items_bubble_tail.h"
#include "bn_sprite_items_fire.h"
#include "bn_sprite_items_spark.h"

#include "crew.h"
#include "trail_data.h"
#include "calendar.h"
#include "pipboy_small_fonts.h"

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

    // Crew cards: a portrait with a health bar beside it
    constexpr int card_y = 49;

    // Camp: where everything stands around the fire. Crew to the right of the fire
    // face left, toward it.
    constexpr int camp_fire_x = 8;
    constexpr int camp_fire_y = 14;
    constexpr int camp_wagon_x = -70;
    constexpr int camp_crew_x[] = { -16, 38, 54, -34, 26 };
    constexpr int camp_crew_y[] = { 0, -2, -4, 3, 5 };
    constexpr int camp_brahmin_x[] = { 88, 106, 72 };

    // The night sky at camp: a deep purple tint
    constexpr int camp_night = 55;

    // Banners sit over the scene, above the caravan
    constexpr int banner_y = -20;
    constexpr int banner_frames = 150;

    // Speech bubbles float above a crew member's head
    constexpr int bubble_y = -2;
    constexpr int bubble_frames = 110;

    template<int Size>
    constexpr int count_of(const char* const (&)[Size])
    {
        return Size;
    }

    // The calendar in the top-left corner
    constexpr int calendar_x = -104;
    constexpr int calendar_y = -64;

    // How far each layer has scrolled. Kept between scenes so the scenery picks up
    // where it left off when the caravan starts moving again.
    bn::fixed sky_x;
    bn::fixed mid_x;
    bn::fixed near_x;
    bn::fixed front_x;

    // Crew walk cycles have this many frames each
    constexpr int crew_frames = 4;

    // Landmarks appear on the horizon this many miles out, starting small and far
    // to the right, and grow and slide closer as the caravan approaches.
    constexpr int landmark_range = 40;
    constexpr int landmark_arrival_x = 44;      // where a landmark stands on arrival
    constexpr int landmark_pixels_per_mile = 3;
    constexpr int landmark_base_y = 8;          // where it meets the ground

    // Stars, as positions in the night sky
    constexpr int star_positions[][2] = {
        { -110, -74 }, { -86, -58 }, { -64, -77 }, { -40, -52 }, { -18, -70 }, { 6, -60 }, { 28, -78 }, { 46, -55 },
        { 70, -72 }, { 94, -60 }, { 112, -76 }, { -98, -40 }, { -52, -36 }, { 12, -40 }, { 60, -38 }, { 104, -44 },
    };

    struct cloud_info
    {
        int x;
        int y;
        int shape;
    };

    constexpr cloud_info cloud_starts[] = { { -90, -60, 0 }, { -30, -66, 1 }, { 30, -50, 1 }, { 100, -64, 0 } };
    constexpr bn::fixed cloud_speeds[] = { 0.12, 0.2, 0.16, 0.14 };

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

travel_scene::travel_scene(const caravan& state, bool camp) :
    _sky(bn::regular_bg_items::bg_sky.create_bg(sky_x, bg_y)),
    _mid(bn::regular_bg_items::bg_mid.create_bg(mid_x, bg_y)),
    _near(bn::regular_bg_items::bg_near.create_bg(near_x, bg_y)),
    _front(bn::regular_bg_items::bg_front.create_bg(front_x, bg_y)),
    _wagon(make_sprite(bn::sprite_items::wagon, wagon_x, wagon_y, wagon_z)),
    _sky_icon(make_sprite(bn::sprite_items::sky_icon, -80, -70, 0, 0)),
    _calendar(make_sprite(bn::sprite_items::calendar, calendar_x, calendar_y, 1, 0)),
    _calendar_tens(make_sprite(bn::sprite_items::calendar_digits, calendar_x - 4, calendar_y + 5, 0, 0)),
    _calendar_ones(make_sprite(bn::sprite_items::calendar_digits, calendar_x + 4, calendar_y + 5, 0, 0)),
    _sun(make_sprite(bn::sprite_items::sun_moon, 0, -60, 10, 3)),
    _moon(make_sprite(bn::sprite_items::sun_moon, 0, -60, 10, 3)),
    _text(fonts::pipboy_small)
{
    _camp = camp;

    if(camp)
    {
        _fire = make_sprite(bn::sprite_items::fire, camp_fire_x, camp_fire_y, crew_z + 1);
        _wagon.set_x(camp_wagon_x);

        for(int index = 0; index < _sparks.max_size(); ++index)
        {
            _sparks.push_back(make_sprite(bn::sprite_items::spark, camp_fire_x, camp_fire_y - (index * 9), 0));
        }

        for(bn::sprite_ptr& puff : _wheel_dust)
        {
            puff.set_visible(false);
        }
    }

    _sky_icon.set_visible(! camp);
    _calendar.set_visible(! camp);
    _calendar_tens.set_visible(! camp);
    _calendar_ones.set_visible(! camp);
    _moon.set_tiles(bn::sprite_items::sun_moon.tiles_item(), 1);

    for(const auto& position : star_positions)
    {
        _stars.push_back(make_sprite(bn::sprite_items::star, position[0], position[1], 11, 3));
    }

    for(const cloud_info& cloud : cloud_starts)
    {
        _clouds.push_back(make_sprite(bn::sprite_items::clouds, cloud.x, cloud.y, 9, 3));
        _clouds.back().set_tiles(bn::sprite_items::clouds.tiles_item(), cloud.shape);
    }

    _sky.set_priority(3);
    _mid.set_priority(2);
    _near.set_priority(1);
    _front.set_priority(0);

    for(int member = 0; member < crew::count; ++member)
    {
        _health_bars.push_back(make_sprite(bn::sprite_items::health_bar, card_x(member) + 8, card_y, 0, 0));
        _portraits.push_back(make_sprite(bn::sprite_items::portraits, card_x(member) - 16, card_y, 0, 0));
        _portraits.back().set_visible(! camp);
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

    if(_camp)
    {
        _weather = weather::clear;
    }
    else if(roll < (mojave ? rules::dust_chance_mojave : rules::dust_chance_california))
    {
        _weather = weather::dust;
    }
    else if(mojave && random.get_int(100) < rules::heat_chance_mojave)
    {
        _weather = weather::heat;
    }

    // What the landmark ahead needs to know to move smoothly through the day
    _landmark = state.next_landmark;
    _miles_left = miles_to_next_landmark(state);
    int brahmin_index = bn::min(state.brahmin, 3);
    _daily_miles = rules::paces[state.pace].miles * rules::brahmin_speed_percent[brahmin_index] / 100;

    // Today's date on the calendar
    date today = date_on(state.day);
    _calendar.set_tiles(bn::sprite_items::calendar.tiles_item(), today.month - 1);
    _calendar_ones.set_tiles(bn::sprite_items::calendar_digits.tiles_item(), today.day % 10);

    if(today.day >= 10)
    {
        _calendar_tens.set_tiles(bn::sprite_items::calendar_digits.tiles_item(), today.day / 10);
        _calendar_tens.set_x(calendar_x - 4);
        _calendar_ones.set_x(calendar_x + 4);
        _calendar_tens.set_visible(! _camp);
    }
    else
    {
        _calendar_ones.set_x(calendar_x);
        _calendar_tens.set_visible(false);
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

    // What each crew member might say today, going by how they're doing
    for(int member = 0; member < crew::count; ++member)
    {
        const crew_member& person = state.crew[member];
        const char* const* lines = crew::say_fine;
        int count = count_of(crew::say_fine);

        if(person.sick)
        {
            lines = crew::say_sick;
            count = count_of(crew::say_sick);
        }
        else if(person.dehydrated)
        {
            lines = crew::say_thirsty;
            count = count_of(crew::say_thirsty);
        }
        else if(person.rads >= rules::rads_mild)
        {
            lines = crew::say_rad_sick;
            count = count_of(crew::say_rad_sick);
        }
        else if(person.injured)
        {
            lines = crew::say_injured;
            count = count_of(crew::say_injured);
        }
        else if(person.addicted)
        {
            lines = crew::say_addicted;
            count = count_of(crew::say_addicted);
        }
        else if(state.food == 0)
        {
            lines = crew::say_hungry;
            count = count_of(crew::say_hungry);
        }
        else if(person.health < rules::health_poor)
        {
            lines = crew::say_weak;
            count = count_of(crew::say_weak);
        }

        _lines[member] = person.alive ? lines : nullptr;
        _line_counts[member] = count;
    }

    _build_caravan(state);
}

void travel_scene::show_banner(const bn::string_view& text, banner_icon icon)
{
    _banner.clear();

    if(text.empty())
    {
        return;
    }

    // Left end (with room for the icon), as many middles as the text needs, right end
    bool has_icon = icon != banner_icon::none;
    int text_width = _text.width(text);
    int content = (has_icon ? 18 : 6) + text_width + 6;
    int middles = bn::max(0, (content + 4 - 32 + 15) / 16);
    int width = 32 + (middles * 16);
    int left = -width / 2;

    auto piece = [this](int x, int frame)
    {
        bn::sprite_ptr sprite = make_sprite(bn::sprite_items::banner, x, banner_y, 3, 0);
        sprite.set_tiles(bn::sprite_items::banner.tiles_item(), frame);
        _banner.push_back(bn::move(sprite));
    };

    piece(left + 8, 0);

    for(int index = 0; index < middles; ++index)
    {
        piece(left + 24 + (index * 16), 1);
    }

    piece(left + width - 8, 2);

    if(has_icon)
    {
        bn::sprite_ptr sprite = make_sprite(bn::sprite_items::banner_icons, left + 11, banner_y, 1, 0);
        sprite.set_tiles(bn::sprite_items::banner_icons.tiles_item(), int(icon) - 1);
        _banner.push_back(bn::move(sprite));
    }

    int first_text = _banner.size();
    _text.set_left_alignment();
    _text.generate(left + (has_icon ? 20 : 6), banner_y, text, _banner);

    for(int index = first_text; index < _banner.size(); ++index)
    {
        _banner[index].set_bg_priority(0);
        _banner[index].set_z_order(0);
    }

    _banner_frames = banner_frames;
}

void travel_scene::_update_banner()
{
    if(_banner_frames > 0 && --_banner_frames == 0)
    {
        _banner.clear();
    }
}

void travel_scene::_say(int member, const char* line)
{
    _bubble.clear();

    int text_width = _text.width(line);
    int middles = (text_width + 2 + 7) / 8;
    int width = 16 + (middles * 8);
    int x = bn::clamp(crew_x[member], -116 + (width / 2), 116 - (width / 2));
    int left = x - (width / 2);

    auto piece = [this](int piece_x, int frame)
    {
        bn::sprite_ptr sprite = make_sprite(bn::sprite_items::bubble, piece_x, bubble_y, 3, 0);
        sprite.set_tiles(bn::sprite_items::bubble.tiles_item(), frame);
        _bubble.push_back(bn::move(sprite));
    };

    piece(left + 4, 0);

    for(int index = 0; index < middles; ++index)
    {
        piece(left + 12 + (index * 8), 1);
    }

    piece(left + width - 4, 2);
    _bubble.push_back(make_sprite(bn::sprite_items::bubble_tail, crew_x[member], bubble_y + 10, 3, 0));

    int first_text = _bubble.size();
    _text.set_center_alignment();
    _text.generate(x, bubble_y, line, _bubble);

    for(int index = first_text; index < _bubble.size(); ++index)
    {
        _bubble[index].set_bg_priority(0);
        _bubble[index].set_z_order(0);
    }

    _bubble_frames = bubble_frames;
}

void travel_scene::_update_bubbles()
{
    if(_bubble_frames > 0)
    {
        if(--_bubble_frames == 0)
        {
            _bubble.clear();
        }

        return;
    }

    if(--_bubble_wait > 0)
    {
        return;
    }

    _bubble_wait = _random.get_int(150, 330);

    // People with problems speak up more; healthy people chat now and then
    int troubled[crew::count];
    int troubled_count = 0;
    int living[crew::count];
    int living_count = 0;

    for(int member = 0; member < crew::count; ++member)
    {
        if(_lines[member])
        {
            living[living_count++] = member;

            if(_lines[member] != crew::say_fine)
            {
                troubled[troubled_count++] = member;
            }
        }
    }

    int member = -1;

    if(troubled_count && _random.get_int(100) < 75)
    {
        member = troubled[_random.get_int(troubled_count)];
    }
    else if(living_count && _random.get_int(100) < 50)
    {
        member = living[_random.get_int(living_count)];
    }

    if(member >= 0)
    {
        _say(member, _lines[member][_random.get_int(_line_counts[member])]);
    }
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
            int x = _camp ? camp_brahmin_x[index] : brahmin_x[index];
            _brahmin.push_back(make_sprite(bn::sprite_items::brahmin, x, brahmin_y[index], brahmin_z + (index == 1)));
        }
    }

    _crew.clear();
    _crew_members.clear();

    for(int member = 0; member < crew::count; ++member)
    {
        const crew_member& person = state.crew[member];
        bn::sprite_ptr& bar = _health_bars[member];

        // Living faces in color, the dead in grey
        _portraits[member].set_tiles(bn::sprite_items::portraits.tiles_item(),
                                     person.alive ? member : member + crew::count);

        if(person.alive && _camp)
        {
            // Standing around the fire, facing it
            int x = camp_crew_x[member];
            _crew.push_back(make_sprite(bn::sprite_items::crew, x, crew_y + camp_crew_y[member], crew_z));
            _crew.back().set_tiles(bn::sprite_items::crew.tiles_item(), (member * crew_frames) + 1);
            _crew.back().set_horizontal_flip(x > camp_fire_x);
            _crew_members.push_back(member);
            bar.set_visible(false);
        }
        else if(person.alive)
        {
            _crew.push_back(make_sprite(bn::sprite_items::crew, crew_x[member], crew_y, crew_z));
            _crew.back().set_tiles(bn::sprite_items::crew.tiles_item(), member * crew_frames);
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

    if(_camp)
    {
        _update_camp();
        _update_light(frame_in_day);
        _update_banner();
        _update_bubbles();
        _random.update();
        return;
    }

    // Wrap every 256 pixels (the width of the art) so the numbers stay small
    sky_x = (sky_x - sky_speed) % 256;
    mid_x = (mid_x - mid_speed) % 256;
    near_x = (near_x - near_speed) % 256;
    front_x = (front_x - front_speed) % 256;
    _sky.set_x(sky_x);
    _mid.set_x(mid_x);
    _near.set_x(near_x);
    _front.set_x(front_x);

    // Walking and rolling animations. The wagon rocks a little on the broken road.
    _wagon.set_tiles(bn::sprite_items::wagon.tiles_item(), (_frame / 6) % 2);
    _wagon.set_y(wagon_y - ((_frame / 12) % 3 == 0));

    for(int index = 0; index < _brahmin.size(); ++index)
    {
        _brahmin[index].set_tiles(bn::sprite_items::brahmin.tiles_item(), ((_frame / 8) + index) % 4);
    }

    for(int index = 0; index < _crew.size(); ++index)
    {
        int member = _crew_members[index];
        int step = ((_frame / 7) + member) % crew_frames;
        _crew[index].set_tiles(bn::sprite_items::crew.tiles_item(), (member * crew_frames) + step);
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
    _update_landmark(frame_in_day);
    _update_banner();
    _update_bubbles();
    _random.update();
}

void travel_scene::_update_camp()
{
    // The fire flickers and sparks drift up out of it
    _fire->set_tiles(bn::sprite_items::fire.tiles_item(), (_frame / 5) % 4);

    for(int index = 0; index < _sparks.size(); ++index)
    {
        bn::sprite_ptr& spark = _sparks[index];
        spark.set_y(spark.y() - bn::fixed(0.5));
        spark.set_x(camp_fire_x + ((((_frame / 8) + index * 3) % 7) - 3));
        spark.set_tiles(bn::sprite_items::spark.tiles_item(), ((_frame / 6) + index) % 2);

        if(spark.y() < camp_fire_y - 46)
        {
            spark.set_y(camp_fire_y - 4);
        }
    }

    // The brahmin graze, lifting a head now and then
    for(int index = 0; index < _brahmin.size(); ++index)
    {
        _brahmin[index].set_tiles(bn::sprite_items::brahmin.tiles_item(), ((_frame / 45) + index) % 3 == 0 ? 1 : 0);
    }

    // Clouds still drift overhead
    for(int index = 0; index < _clouds.size(); ++index)
    {
        bn::sprite_ptr& cloud = _clouds[index];
        cloud.set_x(cloud.x() - (cloud_speeds[index] / 2));

        if(cloud.x() < -140)
        {
            cloud.set_x(140);
        }
    }
}

void travel_scene::_update_light(int frame_in_day)
{
    if(_camp)
    {
        // A still purple night, lit by the moon and the stars
        bn::color night(9, 5, 17);
        bn::fixed strength = bn::fixed(camp_night) / 100;

        for(bn::regular_bg_ptr* layer : { &_sky, &_mid, &_near, &_front })
        {
            bn::bg_palette_ptr palette = layer->palette();
            palette.set_fade(night, strength);
        }

        bn::sprite_palette_ptr caravan_palette = _wagon.palette();
        caravan_palette.set_fade(night, strength / 2);

        bn::sprite_palette_ptr cloud_palette = _clouds[0].palette();
        cloud_palette.set_fade(night, strength);

        _update_sky(rules::day_length_frames * 90 / 100, camp_night);
        return;
    }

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

    tint time_tint = sky_tint(percent);
    tint light = combine(time_tint, weather_tint);
    bn::color color(light.red, light.green, light.blue);
    bn::fixed strength = bn::fixed(light.strength) / 100;

    for(bn::regular_bg_ptr* layer : { &_sky, &_mid, &_near, &_front })
    {
        bn::bg_palette_ptr palette = layer->palette();
        palette.set_fade(color, strength);
    }

    bn::sprite_palette_ptr caravan_palette = _wagon.palette();
    caravan_palette.set_fade(color, strength);

    bn::sprite_palette_ptr cloud_palette = _clouds[0].palette();
    cloud_palette.set_fade(color, strength);

    if(_landmark_top)
    {
        bn::sprite_palette_ptr landmark_palette = _landmark_top->palette();
        landmark_palette.set_fade(color, strength);
    }

    // Stars come out when it's dark enough, and the sun and moon cross the sky
    bool night = percent < 20 || percent > 62;
    _update_sky(frame_in_day, night ? time_tint.strength : 0);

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

void travel_scene::_update_sky(int frame_in_day, int night_strength)
{
    int percent = frame_in_day * 100 / rules::day_length_frames;

    // The sun is up from sunrise to sunset, the moon the rest of the time.
    // Each follows an arc from the left edge to the right, setting behind the ruins.
    constexpr int sunrise = 8;
    constexpr int sunset = 76;
    bool day = percent >= sunrise && percent < sunset;
    int progress_percent = day ? (percent - sunrise) * 100 / (sunset - sunrise) :
            ((percent + 100 - sunset) % 100) * 100 / (100 - sunset + sunrise);
    bn::fixed progress = bn::fixed(progress_percent) / 100;
    bn::fixed x = -112 + (progress * 224);
    bn::fixed y = -24 - (bn::sin(progress / 2) * 40);

    bn::sprite_ptr& shown = day ? _sun : _moon;
    bn::sprite_ptr& hidden = day ? _moon : _sun;
    shown.set_position(x, y);
    shown.set_visible(true);
    hidden.set_visible(false);

    for(int index = 0; index < _stars.size(); ++index)
    {
        bn::sprite_ptr& star = _stars[index];
        star.set_visible(night_strength >= 30 && _weather != weather::dust);

        // Stars twinkle at their own pace
        star.set_tiles(bn::sprite_items::star.tiles_item(), ((_frame / (12 + (index % 5) * 3)) + index) % 2);
    }

    for(int index = 0; index < _clouds.size(); ++index)
    {
        bn::sprite_ptr& cloud = _clouds[index];
        cloud.set_x(cloud.x() - cloud_speeds[index]);

        if(cloud.x() < -140)
        {
            cloud.set_x(140);
        }
    }
}

void travel_scene::_update_landmark(int frame_in_day)
{
    const bn::sprite_item& item = bn::sprite_items::landmarks;
    bool has_art = (_landmark * 2) + 1 < item.tiles_item().graphics_count();

    // Where the caravan is right now, between the start and end of the day
    int miles = _miles_left - (_daily_miles * frame_in_day / rules::day_length_frames);
    miles = bn::max(miles, 0);
    int x = landmark_arrival_x + (miles * landmark_pixels_per_mile);
    bool visible = has_art && miles <= landmark_range && x - 32 < 124;

    if(! visible)
    {
        _landmark_top.reset();
        _landmark_bottom.reset();
        return;
    }

    if(! _landmark_top)
    {
        _landmark_top = make_sprite(item, x, landmark_base_y, 20, 2);
        _landmark_bottom = make_sprite(item, x, landmark_base_y, 20, 2);
        _landmark_top->set_tiles(item.tiles_item(), _landmark * 2);
        _landmark_bottom->set_tiles(item.tiles_item(), (_landmark * 2) + 1);
    }

    // Far away it's half size; on arrival it's full size
    bn::fixed scale = bn::fixed(1) - (bn::fixed(miles) / (landmark_range * 2));
    _landmark_top->set_scale(scale);
    _landmark_bottom->set_scale(scale);
    // The top half overlaps the bottom by a pixel so no seam shows between them
    _landmark_top->set_position(x, landmark_base_y - (scale * 96) + 1);
    _landmark_bottom->set_position(x, landmark_base_y - (scale * 32));
}
