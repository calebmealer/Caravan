#include "sound.h"

#include "bn_music.h"
#include "bn_music_items.h"
#include "bn_sound_items.h"

#include "game_rules.h"

namespace sound
{

namespace
{
    enum class song
    {
        none,
        title,
        trail,
    };

    song current = song::none;

    void play(const bn::sound_item& item)
    {
        item.play(bn::fixed(rules::sound_volume) / 100);
    }

    void play_music(const bn::music_item& item, song which)
    {
        if(current != which || ! bn::music::playing())
        {
            item.play(bn::fixed(rules::music_volume) / 100);
            current = which;
        }
    }
}

void title_music()
{
    play_music(bn::music_items::campfire, song::title);
}

void trail_music()
{
    play_music(bn::music_items::long15, song::trail);
}

void stop_music()
{
    if(bn::music::playing())
    {
        bn::music::stop();
    }

    current = song::none;
}

void blip()
{
    play(bn::sound_items::blip);
}

void select()
{
    play(bn::sound_items::select);
}

void caps()
{
    play(bn::sound_items::caps);
}

void gunshot()
{
    play(bn::sound_items::gunshot);
}

void alert()
{
    play(bn::sound_items::alert);
}

void geiger()
{
    play(bn::sound_items::geiger);
}

void toll()
{
    play(bn::sound_items::toll);
}

void arrive()
{
    play(bn::sound_items::arrive);
}

void victory()
{
    play(bn::sound_items::victory);
}

}
