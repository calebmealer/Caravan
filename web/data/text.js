/*
 * GAME TEXT
 *
 * Everything the game says, apart from the route (trail.js), the crew
 * (crew.js), the stores (store.js, market.js), the pace and ration choices
 * (rules.js), and the random events (events.txt).
 *
 * Long text wraps by itself. Put \n where you want a line break, or \n\n for
 * a blank line between paragraphs.
 */

// ---- Title screen ---------------------------------------------------------

export const titleContinue = "Continue journey";
export const titleNew = "New journey";
export const titleLooking = "Looking for your journey...";
export const titleSaved = "Day {day} · mile {miles} of {total}";    // under the menu's top edge, when a journey is saved
export const titleConfirm = "Start over? Your journey ({where}) will be lost.";
export const titleKeep = "Keep my journey";
export const titleStartOver = "Start over";
export const titleShortcut = "Start at {name}";
export const titleFooter = "Fan project. Not for sale.";
export const titleTapToStart = "Tap to start";

// ---- Intro (one entry per screen: a heading, then the body) ---------------

export const intro = [
    {
        heading: "The Long 15",
        body: "The year is 2281. The New California Republic has pushed east across the desert, " +
            "and the road that carries it is Interstate 15: the Long 15.\n\n" +
            "Every cap in the west seems to be rolling toward one place. New Vegas.",
    },
    {
        heading: "Your Caravan",
        body: "You have a wagon, four hired hands, and 850 caps.\n\n" +
            "It's 420 miles from Shady Sands to the Strip. Raiders, Legion scouts, and things with " +
            "too many legs are waiting in between.",
    },
    {
        heading: "The Plan",
        body: "Stock up here in Shady Sands, then head south past the ruins of Necropolis to the Hub. " +
            "From there the Long 15 runs east across the Mojave to New Vegas.\n\n" +
            "A good crew can make it in about thirty days.",
    },
];

// ---- Traits (chosen before the store) -------------------------------------

export const traitsHeading = "Choose a Trait";
export const traitWild = "Wild Wasteland";
export const traitWildDescription =
    "Unleashes the most bizarre and silly elements of post-apocalyptic America. Not for the faint " +
    "of heart or the easily irritated.";
export const traitNone = "No trait";
export const traitNoneDescription = "The wasteland, played straight.";

// ---- Towns ----------------------------------------------------------------

export const townSupplies = "Buy supplies";
export const townTrade = "Trade goods";
export const townRepair = "Repair the wagon";
export const townDoctor = "See a doctor";
export const townLeave = "Move on";
export const townPrices = "Prices";
export const townCargo = "Cargo";
export const townRepairCost = "Full repair";
export const townDoctorCost = "Doctor";
export const townStart = "Hit the trail";

export const townSuppliesTip = "Food, water, brahmin, and the rest. Prices here: {n}%.";
export const townTradeTip = "Buy cargo cheap and sell it where it's dear. Cargo: {n}.";
export const townRepairTip = "Wagon condition: {n}%. A full repair costs {cost} caps.";
export const townRepairDone = "Good as new.";
export const townRepairPartial = "Patched up as far as your caps go.";
export const townRepairNone = "The wagon doesn't need any work.";
export const townDoctorTip = "Heals the crew and cures injuries and sickness. Cost: {cost} caps.";
export const townDoctorDone = "The doctor patches everyone up.";
export const townDoctorNone = "Nobody needs a doctor right now.";
export const townCantAfford = "You can't afford that.";
export const townLeaveTip = "Back on the road.";
export const townMap = "Look at the map";
export const townMapTip = "Where you've been, and where the road goes next.";
export const townStartTip = "Head for New Vegas. Make sure you have brahmin, food, and water.";
export const townNeedBrahmin = "You need at least one brahmin to pull the wagon.";

// ---- Supply store and trade -----------------------------------------------

export const storeHeading = "Supplies";
export const storeReturnTip = "Tap − to put back anything you bought on this visit.";
export const tradeHeading = "Trade Goods";
export const tradeFull = "The wagon is full. More brahmin, more room.";
export const tradeNotHere = "Nobody here trades in that.";
export const done = "Done";

// ---- On the trail ---------------------------------------------------------

export const menuContinue = "Continue on the trail";
export const menuSupplies = "Check supplies";
export const menuCrew = "Check on crew";
export const menuPaceRations = "Pace and rations";
export const menuPace = "Pace";
export const menuRations = "Rations";
export const paceMiles = "{n} mi/day";
export const rationFood = "{n} lb/day each";
export const menuRest = "Rest for a day";
export const menuMap = "Look at the map";
export const menuTown = "Back into {name}";              // still in town, before setting out
export const menuExplore = "Look around {name}";         // stopped at a sight
export const menuRestAt = "Make camp at {name}";         // resting at a sight, the first time

// Sights on the road: the caravan rolls past unless you tap to stop
export const sightAhead = "{name} ahead. Tap to stop there.";
export const sightStopping = "Pulling up at {name}.";
export const sightPassed = "Passed by";
export const discovered = "Arrived";
export const journeyEndNote = "Journey's end";

// The map of the route
export const mapHeading = "The Long 15";
export const mapWhere = "Mile {miles} of {total} · Next stop: {name}, {n} mi";
export const mapWhereAt = "Mile {miles} of {total} · {name}";
export const mapTown = "Town · trade, repairs, a doctor";
export const mapSight = "Sight";
export const mapAhead = "{n} mi ahead";
export const mapHere = "You are here";
export const mapBehind = "Visited";
export const mapOffRoute = "Off the caravan route";
export const currently = "Currently: ";
export const travelingHint = "Tap to stop";

// The travel HUD: region names (the Mojave starts at the Mojave Outpost),
// the supply bar, and the line under the date
export const regionCalifornia = "New California Republic";
export const regionMojave = "Mojave Wasteland";
export const hudFood = "Food";
export const hudWater = "Water";
export const hudAmmo = "Ammo";
export const hudMeds = "Meds";
export const hudCaps = "Caps";
export const hudDay = "Day {n}";
export const hudNext = "Next stop";
export const hudMiles = "{n} mi";
export const hudHealth = "Health";
export const hudRads = "Rads";
export const cardOk = "OK";

export const healthWords = ["Good", "Fair", "Poor", "Very poor"];
export const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

// Messages after a day, shown as banners over the scene
export const msgRested = "Your crew rests for a day.";
export const msgNoFood = "Out of food. The crew is starving.";
export const msgNoWater = "Out of water. The crew is parched.";
export const msgWagonFixed = "A wheel cracked. You fit a spare.";
export const msgWeaker = "Your crew is getting weaker.";

// Shown as the day's weather sets in
export const weatherRain = "Rain! Everyone sets out pots and canteens. Water +{n}";
export const weatherDust = "A dust storm. The caravan crawls along, bandanas up.";
export const weatherRadstorm = "A radstorm. The Geiger counter won't stop clicking. Rads +{n}";
export const weatherHeat = "A heat wave. Everyone's drinking more today.";
export const weatherRadstormSheltered = "A radstorm passes over. The crew sits it out under the tarps.";

// At the journey's end: "You came through 3 dust storms and a radstorm."
export const weatherTally = "You came through {list}.";
export const weatherTallyNames = {
    dust: ["a dust storm", "{n} dust storms"], rain: ["a day of rain", "{n} days of rain"],
    radstorm: ["a radstorm", "{n} radstorms"], heat: ["a heat wave", "{n} heat waves"],
};

// The trail menu's look at the sky: the weather coming today
export const forecastLabel = "Sky";
export const forecasts = {
    clear: "Clear", rain: "Rain clouds", dust: "Dust on the horizon", radstorm: "Green clouds, rads", heat: "Scorching",
};

// ---- Crew screen ----------------------------------------------------------

export const crewHeading = "Crew";
export const crewDead = "Dead";
export const treatStimpak = "Use a Stimpak";
export const treatRadaway = "Use RadAway";
export const treatStimpakDescription = "You have {n}. Heals health and treats injuries.";
export const treatRadawayDescription = "You have {n}. Flushes radiation out of the body.";
export const msgStimpakUsed = "{name} feels better.";
export const msgRadawayUsed = "{name}'s rads are down.";
export const msgNoStimpaks = "You don't have any Stimpaks.";
export const msgNoRadaway = "You don't have any RadAway.";
export const msgStimpakNotNeeded = "{name} doesn't need one.";
export const msgRadawayNotNeeded = "{name} has no rads to flush.";

// ---- Random events --------------------------------------------------------

export const eventPrompt = "What do you do?";
export const eventDaysLost = "{n} days lost";
export const eventDayLost = "1 day lost";

// How each supply is named after an event, e.g. "Ammo −20"
export const effectNames = {
    caps: "Caps", food: "Food", water: "Water", ammo: "Ammo", stimpaks: "Stimpaks", radaway: "RadAway",
    brahmin: "Brahmin", parts: "Spare parts", wagon: "Wagon", health: "Crew health", miles: "Miles",
    hurt: "Health", rads: "Rads",
};

// When a brahmin is lost and there's more cargo than the rest can carry
export const effectCargoLeft = "Crates left behind: {n}";

// How each supply is named when a choice needs it: one, then more than one
export const needNames = {
    caps: ["cap", "caps"], food: ["lb of food", "lb of food"], water: ["bottle of water", "bottles of water"],
    ammo: ["round of ammo", "rounds of ammo"], stimpaks: ["Stimpak", "Stimpaks"], radaway: ["RadAway", "RadAway"],
    brahmin: ["brahmin", "brahmin"], parts: ["spare part", "spare parts"],
};

export const needsPrefix = "You need ";
export const needsSpecial = "Nobody has {stat} {n}";

// ---- Supplies screen ------------------------------------------------------

export const suppliesHeading = "Supplies";

// ---- Endings --------------------------------------------------------------

export const died = {
    heading: "Here Lies the Caravan",
    body: "The wasteland finally caught up with you. Whoever's left of your crew splits the cargo and " +
        "scatters, and the traffic on the Long 15 rolls right past your grave.",
};

export const stranded = {
    heading: "The Wagon Is Dead",
    body: "The axle split and you had no parts to fix it. Your crew scattered on foot, and your " +
        "cargo went to the first raider who found it.",
};

export const noBrahmin = {
    heading: "Nothing to Pull the Wagon",
    body: "Your last brahmin is gone, and a wagon doesn't pull itself. You sell what you can carry " +
        "to the next caravan that passes and walk the rest of the way with empty pockets.",
};

export const scoreHeading = "Journey's End";
export const playAgain = "Back to the title";
