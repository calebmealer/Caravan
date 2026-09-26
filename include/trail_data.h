/*
 * THE ROUTE
 *
 * Every stop on the trail, in order, from the start to the destination.
 * You can rename stops, rewrite their text, change distances, or add and
 * remove stops. Keep them in order of miles, first at 0 and last at the finish.
 *
 * Each stop has:
 *   name        - shown on screen (keep it under about 20 characters)
 *   mile        - how far from the start
 *   settlement  - true for towns you can trade in, false for sights
 *   arrival     - shown when the caravan arrives. Write as much as you like;
 *                 it wraps and splits into pages by itself.
 *                 Put \n where you want a line break.
 *
 * Towns also have:
 *   supplies    - supply prices in percent: 100 is normal, 130 is 30% dearer
 *   goods       - the price of each trade good, in the order listed in
 *                 market_data.h: hides, medicine, scrap, books, moonshine.
 *                 Use 0 for a good the town doesn't trade in.
 *                 You pay this to buy; selling gets you less (see game_rules.h).
 *                 At New Vegas, anything left in the wagon sells at its prices.
 *
 * Sights leave those two out.
 */

#ifndef TRAIL_DATA_H
#define TRAIL_DATA_H

#include "market_data.h"

namespace trail
{

struct landmark
{
    const char* name;
    int mile;
    bool settlement;
    const char* arrival;
    int supplies = 100;
    int goods[market::goods_count] = {};
};

constexpr landmark landmarks[] = {
    {
        "Shady Sands", 0, true,
        "The capital of the New California Republic, grown from a walled farming village into the "
        "biggest city in the west.",
        100, { 8, 30, 12, 20, 0 }
    },
    {
        "Necropolis", 95, false,
        "The ruins of Necropolis, the old ghoul city, lie half-buried in sand. Most of the ghouls "
        "moved on long ago.\n\n"
        "The few who stayed don't like visitors, and they aren't shy about saying so."
    },
    {
        "The Hub", 170, true,
        "The Hub, the oldest trading town in the west. Caravan houses have run their business from here "
        "since before the NCR had a flag.\n\n"
        "Water merchants, gun runners, and brahmin barons all haggle in the same dusty streets.",
        110, { 10, 35, 10, 24, 12 }
    },
    {
        "Baker", 235, false,
        "The ruins of Baker sit at the edge of a dry lake. The town's giant thermometer is still "
        "standing, its dial stuck at 134 degrees.\n\n"
        "Nobody has ever checked whether it's broken."
    },
    {
        "Mojave Outpost", 300, true,
        "Two giant statues of NCR Rangers shake hands over the highway, marking the border of the Mojave.\n\n"
        "The outpost is crowded with troopers, prospectors, and caravaners who turned back. "
        "Some of them warn you about what's ahead.",
        140, { 14, 60, 15, 26, 20 }
    },
    {
        "Primm", 345, true,
        "Primm was built for gamblers passing through. Now its hotels hold whoever can defend them.\n\n"
        "A rusted roller coaster twists around the Bison Steve Hotel, and the townsfolk watch the road "
        "for escaped convicts.",
        125, { 16, 45, 20, 30, 24 }
    },
    {
        "Sloan", 385, false,
        "The quarry town of Sloan is quiet. The workers left when something moved into the quarry.\n\n"
        "Smart travelers keep their voices down and their wheels on the road."
    },
    {
        "New Vegas", 420, true,
        "The lights of the Strip rise out of the desert, still glowing after two hundred years.\n\n"
        "You roll your wagon through the gates of Freeside with whatever you have left. "
        "You made it to New Vegas.",
        150, { 24, 50, 18, 48, 30 }
    },
};

constexpr int landmark_count = sizeof(landmarks) / sizeof(landmarks[0]);

// Total length of the trail: the mile of the last stop.
constexpr int length = landmarks[landmark_count - 1].mile;

}

#endif
