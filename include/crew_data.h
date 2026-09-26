/*
 * THE CREW
 *
 * Who's in the caravan, and everything the game says about their health.
 * All placeholders: rename, rewrite, and re-flavor freely.
 *
 * Anywhere you see {name}, the game puts in the crew member's name.
 */

#ifndef CREW_DATA_H
#define CREW_DATA_H

namespace crew
{

// ---- The crew -------------------------------------------------------------
// The first person is you, the caravan master. If you die, the run is over.
// Names must be short (about 10 characters). Descriptions get two lines on
// the crew screen, so keep them under about 60 characters.
//
// S.P.E.C.I.A.L. runs from 1 to 10 for each stat, in this order:
//   Strength, Perception, Endurance, Charisma, Intelligence, Agility, Luck
// Like a new Fallout character, each person here has 40 points in total,
// but that's just a guideline.
//
// What the stats do:
//   - Events can have choices that need a stat, like [CHA 7]. The choice
//     unlocks if anyone in the crew has it, and that person is the one the
//     event names.
//   - Your Charisma (the first person's) lowers store prices.
//   - The crew's best Intelligence makes Stimpaks heal more.
//   - Each person's Endurance makes them less likely to fall sick.

struct member_info
{
    const char* name;
    const char* description;
    int special[7];
};

constexpr member_info members[] = {
    //                                                                 S  P  E  C  I  A  L
    { "Marlow", "That's you. Caravan master, and the one who gets blamed.", { 5, 5, 5, 8, 6, 5, 6 } },
    { "Juno", "Scout. Spots trouble a mile off, then heads right for it.",  { 4, 9, 5, 3, 5, 8, 6 } },
    { "Big Tom", "Brahmin driver. Talks to the brahmin more than to people.", { 9, 4, 9, 4, 3, 4, 7 } },
    { "Doc Ines", "Medic. Trained by the Followers of the Apocalypse.",      { 3, 6, 5, 6, 9, 5, 6 } },
    { "Rook", "Gunhand. Ex-NCR trooper who won't say why he left.",        { 7, 7, 7, 3, 4, 7, 5 } },
};

// How the stats are named on screen.
constexpr const char* special_names[] = {
    "Strength", "Perception", "Endurance", "Charisma", "Intelligence", "Agility", "Luck"
};

constexpr const char* special_letters[] = { "S", "P", "E", "C", "I", "A", "L" };

constexpr int count = sizeof(members) / sizeof(members[0]);

// ---- Conditions -----------------------------------------------------------
// Short names shown on the crew screen, in this order:
// injured, sick, dehydrated, addicted, rad sick (keep them under 9 letters)

constexpr const char* condition_names[] = { "Injured", "Sick", "Thirsty", "Addicted", "Rad sick" };

constexpr const char* healthy = "No problems";

// Shown on the trail when someone comes down with something. One line each.
constexpr const char* fell_sick = "{name} has come down with a fever.";
constexpr const char* got_rad_sick = "{name} is showing signs of rad sickness.";

// Summary lines after an event, one line each.
constexpr const char* now_injured = "{name} is injured";
constexpr const char* now_sick = "{name} is sick";
constexpr const char* now_addicted = "{name} is hooked on chems";

// ---- Speech bubbles ---------------------------------------------------------
// While the caravan travels, crew members sometimes say something over their
// heads, picked at random from the list that fits them. Keep each line short
// (about 16 characters). Add or remove lines freely.

constexpr const char* say_sick[] = { "*cough*", "*cough cough*", "Ugh...", "I feel awful." };
constexpr const char* say_injured[] = { "Ow...", "My leg...", "Hurts to walk." };
constexpr const char* say_thirsty[] = { "Water...", "So thirsty..." };
constexpr const char* say_hungry[] = { "So hungry...", "*stomach growls*" };
constexpr const char* say_addicted[] = { "Need Jet...", "Just one hit..." };
constexpr const char* say_rad_sick[] = { "*retch*", "I'm glowing..." };
constexpr const char* say_weak[] = { "Need to rest...", "Can't go on..." };
constexpr const char* say_fine[] = {
    "Vegas, baby!", "Nice day for it.", "Keep moving.", "Watch for raiders.", "Hot out here.",
    "Smell that? Rads.", "Any water left?", "Patrolling...",
};

// ---- Deaths ---------------------------------------------------------------
// How each cause of death is announced, Oregon Trail style.

constexpr const char* died_exhaustion = "{name} has died of exhaustion.";
constexpr const char* died_starvation = "{name} has starved to death.";
constexpr const char* died_thirst = "{name} has died of thirst.";
constexpr const char* died_wounds = "{name} has died of infected wounds.";
constexpr const char* died_sickness = "{name} has died of a fever.";
constexpr const char* died_radiation = "{name} has died of radiation poisoning.";
constexpr const char* died_withdrawal = "{name} has died of chem withdrawal.";
constexpr const char* died_violence = "{name} didn't survive.";

// After a death, one of these is picked at random.
constexpr const char* burials[] = {
    "You bury {name} beside the road, under a cairn of rocks and a rusted hubcap.",
    "The crew scratches {name}'s name into a road sign, and the caravan moves on.",
    "There's no time for a proper grave. You wrap {name} in a tarp and say a few words.",
    "You leave {name} beneath a Joshua tree, with a bottle of Sunset Sarsaparilla for the road.",
};

constexpr int burial_count = sizeof(burials) / sizeof(burials[0]);

constexpr const char* death_heading = "REST IN PEACE";

}

#endif
