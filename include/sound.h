/*
 * Music and sound effects. The audio files are in audio/ (made by
 * tools/make_audio.py); volumes are in game_rules.h.
 */

#ifndef SOUND_H
#define SOUND_H

namespace sound
{

// Music. Asking for the song that's already playing does nothing.
void title_music();
void trail_music();
void stop_music();

// Sound effects
void blip();        // moving through a menu
void select();      // choosing something
void caps();        // buying or selling
void gunshot();
void alert();       // an event happens
void geiger();      // taking rads
void toll();        // a death
void arrive();      // reaching a stop
void victory();     // reaching New Vegas

}

#endif
