/*
 * Crew members: their health, conditions, and deaths.
 */

#ifndef CREW_H
#define CREW_H

#include "bn_random.h"
#include "bn_string.h"

#include "caravan.h"

namespace ui
{
    class screen;
}

namespace crew
{

int living(const caravan& state);

// Average health of everyone still alive.
int average_health(const caravan& state);

// S.P.E.C.I.A.L. stat numbers, in the order of the letters.
enum special_stat
{
    strength,
    perception,
    endurance,
    charisma,
    intelligence,
    agility,
    luck,
};

// Who in the living crew has the highest of a stat (hired hands win ties).
int best_at(const caravan& state, int stat);

// How much Stimpaks heal, after the crew's Intelligence bonus.
int stimpak_heal(const caravan& state);

// A store price after your Charisma discount.
int barter_price(int price);

// What selling something is worth, after the sell cut and your Charisma.
int barter_sell_price(int price);

// A random living crew member, preferring the hired hands over you.
int pick_victim(const caravan& state, bn::random& random);

// Changes someone's health, marking them dead if it reaches 0.
void change_health(crew_member& member, int amount, death_cause cause);

void add_rads(crew_member& member, int amount);

// Copies text into output, putting the name wherever {name} appears.
void append_with_name(bn::istring& output, const bn::string_view& text, const bn::string_view& name);

// One day of health changes for everyone. Returns a message worth stopping
// for, like someone falling sick, or an empty one.
message_text daily_health(caravan& state, bn::random& random, bool resting, bool starving, bool parched,
                          banner_icon& icon);

// Shows a page for each crew member who died since the last call.
void announce_deaths(ui::screen& screen, caravan& state, bn::random& random);

// The crew screen: everyone's health, and treating them with medicine.
void crew_screen(ui::screen& screen, caravan& state);

}

#endif
