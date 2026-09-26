/*
 * TRADE GOODS
 *
 * The cargo your caravan can buy in one town and sell in another. Each town's
 * prices are in trail_data.h, listed in the same order as the goods here.
 *
 * Each good has:
 *   name         - shown in the trade screen (keep it under about 14 characters)
 *   description  - shown while it's picked (up to 2 lines)
 */

#ifndef MARKET_DATA_H
#define MARKET_DATA_H

namespace market
{

struct good
{
    const char* name;
    const char* description;
};

constexpr good goods[] = {
    { "Brahmin hides", "Tanned hides from the NCR ranches. Cheap out west, prized in Vegas." },
    { "Medicine", "Doctor's bags and healing powder. The army pays well for it." },
    { "Scrap metal", "Salvage by the crate. Every town needs it, none pay much." },
    { "Pre-war books", "Rare and fragile. The rich on the Strip collect them." },
    { "Moonshine", "Rotgut from the Hub's stills. Goes down easy in the Mojave." },
};

// Don't change this line: it counts the goods above.
constexpr int goods_count = sizeof(goods) / sizeof(goods[0]);

}

#endif
