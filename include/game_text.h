/*
 * GAME TEXT
 *
 * Everything the game says, apart from the route (trail_data.h), the store
 * (store_data.h), and the pace and ration choices (game_rules.h).
 *
 * Long text wraps and splits into pages by itself. Put \n where you want a
 * line break, or \n\n for a blank line between paragraphs.
 * Short labels and messages must fit on one line (about 30 characters).
 */

#ifndef GAME_TEXT_H
#define GAME_TEXT_H

namespace text
{

// ---- Title screen ---------------------------------------------------------

// The logo itself is a picture: graphics/logo.bmp
constexpr const char* title_continue = "Continue journey";
constexpr const char* title_new = "New journey";
constexpr const char* title_footer = "Fan project - not for sale";

// ---- Intro (one entry per screen: a heading, then the body) ---------------

struct page
{
    const char* heading;
    const char* body;
};

constexpr page intro[] = {
    {
        "THE LONG 15",
        "The year is 2281. The New California Republic has pushed east across the desert, "
        "and the road that carries it is Interstate 15: the Long 15.\n\n"
        "Every cap in the west seems to be rolling toward one place. New Vegas."
    },
    {
        "YOUR CARAVAN",
        "You have a wagon, four hired hands, and 800 caps.\n\n"
        "It's 420 miles from Shady Sands to the Strip. Raiders, Legion scouts, and things with "
        "too many legs are waiting in between."
    },
    {
        "THE PLAN",
        "Stock up here in Shady Sands, then head south past the ruins of Necropolis to the Hub. "
        "From there the Long 15 runs east across the Mojave to New Vegas.\n\n"
        "A good crew can make it in about thirty days.\n\n"
        "In the store, press Left and Right to buy or put things back."
    },
};

constexpr int intro_count = sizeof(intro) / sizeof(intro[0]);

// ---- Traits (chosen before the store) -------------------------------------

constexpr const char* traits_heading = "CHOOSE A TRAIT";
constexpr const char* trait_wild = "Wild Wasteland";
constexpr const char* trait_wild_description =
    "Unleashes the most bizarre and silly elements of post-apocalyptic America. Not for the faint "
    "of heart or the easily irritated.";
constexpr const char* trait_none = "No trait";
constexpr const char* trait_none_description = "The wasteland, played straight.";

// ---- Towns ----------------------------------------------------------------

constexpr const char* town_supplies = "Buy supplies";
constexpr const char* town_trade = "Trade goods";
constexpr const char* town_repair = "Repair the wagon";
constexpr const char* town_doctor = "See a doctor";
constexpr const char* town_leave = "Move on";
constexpr const char* town_start = "Hit the trail";

constexpr const char* town_supplies_tip = "Food, water, brahmin, and the rest. Prices here: ";
constexpr const char* town_trade_tip = "Buy cargo cheap and sell it where it's dear. Cargo: ";
constexpr const char* town_repair_tip = "Wagon condition: ";
constexpr const char* town_repair_cost = "%. A full repair costs ";
constexpr const char* town_repair_done = "Good as new.";
constexpr const char* town_repair_none = "The wagon doesn't need any work.";
constexpr const char* town_doctor_tip = "Heals the crew and cures injuries and sickness. Cost: ";
constexpr const char* town_doctor_done = "The doctor patches everyone up.";
constexpr const char* town_doctor_none = "Nobody needs a doctor right now.";
constexpr const char* town_cant_afford = "You can't afford that.";
constexpr const char* town_leave_tip = "Back on the road.";
constexpr const char* town_start_tip = "Head for New Vegas. Make sure you have brahmin, food, and water.";
constexpr const char* town_need_brahmin = "You need at least one brahmin to pull the wagon.";
constexpr const char* caps_suffix = " caps.";

// ---- Supply store ---------------------------------------------------------

constexpr const char* store_heading = "SUPPLIES";
constexpr const char* store_leave = "Done";
constexpr const char* store_leave_tip = "Back to town. Left takes back anything you bought on this visit.";

// ---- Trade screen ---------------------------------------------------------

constexpr const char* trade_heading = "TRADE GOODS";
constexpr const char* trade_columns = "Have   Buy  Sell";
constexpr const char* trade_controls = "Left: sell    Right: buy";
constexpr const char* trade_full = "The wagon is full. More brahmin, more room.";
constexpr const char* trade_not_here = "Nobody here trades in that.";

// ---- On the trail ---------------------------------------------------------

constexpr const char* menu_continue = "Continue on the trail";
constexpr const char* menu_supplies = "Check supplies";
constexpr const char* menu_crew = "Check on crew";
constexpr const char* menu_pace_rations = "Pace and rations";
constexpr const char* menu_pace = "Change pace";
constexpr const char* menu_rations = "Change rations";
constexpr const char* currently = "Currently: ";
constexpr const char* menu_rest = "Rest for a day";

constexpr const char* traveling_hint = "A: stop";
constexpr const char* card_ok = "OK";

constexpr const char* health_words[] = { "Good", "Fair", "Poor", "Very poor" };

constexpr const char* month_names[] = {
    "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
};

// Messages after a day. These must fit on one line.
constexpr const char* msg_rested = "Your crew rests for a day.";
constexpr const char* msg_no_food = "Out of food. The crew is starving.";
constexpr const char* msg_no_water = "Out of water. The crew is parched.";
constexpr const char* msg_wagon_fixed = "A wheel cracked. You fit a spare.";
constexpr const char* msg_weaker = "Your crew is getting weaker.";

// ---- Crew screen ----------------------------------------------------------
// Names, descriptions, and death messages are in crew_data.h.

constexpr const char* crew_heading = "CREW";
constexpr const char* crew_dead = "Dead";
constexpr const char* crew_hint = "A: treat   B: back";
constexpr const char* crew_hint_dead = "B: back";

constexpr const char* treat_stimpak = "Use a Stimpak";
constexpr const char* treat_radaway = "Use RadAway";
constexpr const char* treat_you_have = "You have ";
constexpr const char* treat_stimpak_description = ". Heals health and treats injuries.";
constexpr const char* treat_radaway_description = ". Flushes radiation out of the body.";

constexpr const char* msg_stimpak_used = "{name} feels better.";
constexpr const char* msg_radaway_used = "{name}'s rads are down.";
constexpr const char* msg_no_stimpaks = "You don't have any Stimpaks.";
constexpr const char* msg_no_radaway = "You don't have any RadAway.";
constexpr const char* msg_stimpak_not_needed = "{name} doesn't need one.";
constexpr const char* msg_radaway_not_needed = "{name} has no rads to flush.";

constexpr const char* choose_hint = "A: choose   B: back";

// ---- Random events --------------------------------------------------------
// The events themselves are in events/events.txt.

constexpr const char* event_prompt = "What do you do?";
constexpr const char* event_needs = "You need ";
constexpr const char* event_needs_and = " and ";
constexpr const char* event_needs_special = "Nobody has ";
constexpr const char* event_days_lost = " days lost";
constexpr const char* event_day_lost = "1 day lost";

// How each supply is named after an event, e.g. "Ammo -20".
// Same order as the list of supplies in events.txt.
constexpr const char* effect_names[] = {
    "Caps", "Food", "Water", "Ammo", "Stimpaks", "RadAway", "Brahmin", "Spare parts", "Wagon",
    "Crew health", "Days", "Miles", "Health", "Rads", "", "", "", "", "", "", "", "", "", ""
};

// How each supply is named when a choice needs it, e.g. "You need 20 ammo".
// The first list is for one ("You need 1 Stimpak"), the second for more.
constexpr const char* need_names_one[] = {
    "cap", "lb of food", "bottle of water", "ammo", "Stimpak", "RadAway", "brahmin", "spare part",
    "wagon condition", "crew health", "day", "mile", "", "", "", "", "", "", "", "", "", "", "", ""
};

constexpr const char* need_names[] = {
    "caps", "lb of food", "bottles of water", "ammo", "Stimpaks", "RadAway", "brahmin", "spare parts",
    "wagon condition", "crew health", "days", "miles", "", "", "", "", "", "", "", "", "", "", "", ""
};

// ---- Supplies screen ------------------------------------------------------

constexpr const char* supplies_heading = "SUPPLIES";
constexpr const char* supplies_hint = "B: back";

// ---- Endings --------------------------------------------------------------

constexpr page died = {
    "HERE LIES THE CARAVAN",
    "The wasteland finally caught up with you. Whoever's left of your crew splits the cargo and "
    "scatters, and the traffic on the Long 15 rolls right past your grave."
};

constexpr page stranded = {
    "THE WAGON IS DEAD",
    "The axle split and you had no parts to fix it. Your crew scattered on foot, and your "
    "cargo went to the first raider who found it."
};

constexpr page no_brahmin = {
    "NOTHING TO PULL THE WAGON",
    "Your last brahmin is gone, and a wagon doesn't pull itself. You sell what you can carry "
    "to the next caravan that passes and walk the rest of the way with empty pockets."
};

constexpr const char* score_heading = "JOURNEY'S END";
constexpr const char* play_again = "START: back to title";

}

#endif
