/*
 * THE STARTING STORE
 *
 * What the Shady Sands supply store sells before the caravan leaves.
 *
 * Each item has:
 *   name    - shown in the list (keep it short)
 *   unit    - shown after the amount, like "lb" (can be "")
 *   bundle  - how many you get per purchase
 *   price   - caps per bundle, before your Charisma discount
 *   tip     - shown under the list while the item is picked (up to 2 lines)
 *   stock   - which supply it adds to (leave these as they are)
 */

#ifndef STORE_DATA_H
#define STORE_DATA_H

#include "caravan.h"

namespace store
{

struct item
{
    const char* name;
    const char* unit;
    int bundle;
    int price;
    const char* tip;
    int caravan::* stock;
};

constexpr item items[] = {
    { "Brahmin", "", 1, 60, "Brahmin pull the wagon. With fewer than three, you'll crawl.", &caravan::brahmin },
    { "Food", "lb", 10, 10, "Each person eats 1 to 3 lb a day, depending on rations.", &caravan::food },
    { "Water", "btl", 5, 5, "One bottle per person each day. More at a grueling pace.", &caravan::water },
    { "Spare parts", "", 1, 25, "Wheels crack and axles snap. Parts keep you rolling.", &caravan::spare_parts },
    { "Ammo", "rds", 20, 15, "Raiders don't negotiate. Well, not often.", &caravan::ammo },
    { "Stimpaks", "", 1, 50, "Patches up your crew on the road. Worth every cap.", &caravan::stimpaks },
    { "RadAway", "", 1, 40, "Flushes out radiation. The Mojave has hot spots.", &caravan::radaway },
};

constexpr int item_count = sizeof(items) / sizeof(items[0]);

}

#endif
