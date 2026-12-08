/*
 * GAME RULES AND BALANCE
 *
 * The numbers that decide how hard the trail is. Change them and reload the
 * game to try a different balance. The pace and ration lists also hold the
 * names and descriptions players see when choosing them.
 */

// ---- Starting out ---------------------------------------------------------

export const startingCaps = 850;

// The date the caravan leaves Shady Sands: early October 2281, so that Nipton has
// burned and the Powder Gangers are eyeing Goodsprings by the time you get there.
export const startYear = 2281;
export const startMonth = 10;
export const startDay = 1;

// A shortcut on the title screen that starts a new journey at a later stop,
// for trying out the end of the trail. Put a stop's name from trail.js here,
// or "" to hide the shortcut.
export const shortcutStart = "";

// ---- Time -----------------------------------------------------------------

// How long one day on the trail takes on screen, in seconds. The sky goes
// through a full day and night in this time.
export const daySeconds = 10;

// How long the campfire scene shows when the crew rests (a tap skips it).
export const restSeconds = 3.5;

// Sights (stops that aren't towns) go by without stopping. A tap while one is within the
// day's travel stops the caravan there for the day; this many miles after passing one, a
// tap still pulls up at it.
export const sightStopGrace = 3;

// How long the caravan stands in front of a stop, its name showing, before the page about it
export const arrivalSeconds = 2.4;

// Random wobble in miles traveled each day (plus or minus this many).
export const dailyMilesWobble = 2;

// Chance of a road event on each travel day that has no part of a crew story, in
// percent. The events themselves are written in events.txt.
export const eventChance = 50;

// An event can't happen again until this many other events have happened.
export const eventRepeatGap = 3;

// Follow-up events (ones with "after:" in events.txt) count this many times their
// weight once they're possible, so the choices that set them up usually pay off
// before the journey ends. 1 treats them like any other event.
export const followUpBoost = 6;
// And one isn't left to chance once its stretch of road is nearly behind you: with this
// many miles or fewer left in its "where:", it happens that day.
export const followUpUrgentMiles = 40;

// The crew's own stories (events marked "crew:" in events.txt) come up on their own:
// on a travel day, this percent chance that the next part of someone's story happens,
// if one is ready, but never on two days closer together than storyGapDays. The rest
// of the days are left for road events.
export const storyChance = 25;
export const storyGapDays = 2;
// A story part isn't left to chance once its stretch of road is nearly behind you:
// with this many miles or fewer left in its "where:", it happens that day.
export const storyUrgentMiles = 50;

// Road events written for one short stretch of the trail (a "where: miles" range of
// localEventMiles or less) count this many times their weight while the caravan is on
// it, so each part of the road gets its own events. 1 treats them like any other.
export const localEventBoost = 5;
export const localEventMiles = 100;

// Events that wait for weather ("weather:" in events.txt) count this many times
// their weight on a day with that weather, so they come up when it arrives.
export const weatherEventBoost = 12;

// Chance of weather on each travel day, in percent. Checked in this order (dust, rain,
// radstorm, then heat), so a dust storm day can't also be a rain day, and each one is
// a little rarer than its number: heat comes out near 20% of Mojave days.
export const dustChanceCalifornia = 10;
export const dustChanceMojave = 25;
export const rainChanceCalifornia = 10;   // rain, with puddles on the road
export const rainChanceMojave = 4;
export const radstormChanceMojave = 6;    // green skies, green lightning, a Geiger tick with each flash
export const heatChanceMojave = 30;

// What weather does to a day on the trail:
// weatherMiles: percent of a normal day's miles covered in each kind of weather
export const weatherMiles = { dust: 90, rain: 95, radstorm: 90, heat: 100 };
export const rainWater = 2;               // bottles collected per living crew member on a rainy day
export const radstormRads = [10, 25];     // rads each crew member takes in a radstorm (lowest, highest)
export const heatThirst = 1;              // extra bottle each person drinks on a heat wave day (resting too)
export const mojaveMile = 300;

// From here (Sloan) the Strip rises on the horizon and the road runs through
// the ruined outskirts of New Vegas.
export const vegasMile = 385;

// From here (Baker) the city ruins give way to the open highway: mountains, roadside
// diners and motels, and wrecked cars all the way to the Mojave.
export const highwayMile = 235;

// ---- Temperature (shown on the HUD, in °F) --------------------------------
// Coolest before dawn and hottest in the afternoon: [night, day] for each region.

export const temperatureCalifornia = [58, 86];
export const temperatureMojave = [64, 99];
export const temperatureHeatWave = 9;     // added during a heat haze
export const temperatureDust = -4;        // added during a dust storm
export const temperatureRain = -10;       // added during rain
export const temperatureRadstorm = -3;    // added during a radstorm

// ---- Pace -----------------------------------------------------------------
// miles:       miles per day with 3 or more brahmin
// healthCost:  crew health lost per day
// wagonWear:   wagon condition lost per day (the wagon starts at 100)
// water:       bottles each crew member drinks per day

export const paces = [
    { name: "Steady", description: "An easy pace with plenty of breaks. About thirty days to New Vegas.",
      miles: 16, healthCost: 0, wagonWear: 1, water: 1 },
    { name: "Strenuous", description: "Push from dawn to dusk. Faster, but the crew and the wagon feel it.",
      miles: 20, healthCost: 3, wagonWear: 2, water: 1 },
    { name: "Grueling", description: "March through the heat of the day. Fast, thirsty, and dangerous.",
      miles: 25, healthCost: 7, wagonWear: 4, water: 2 },
];

export const defaultPace = 0;

// ---- Rations --------------------------------------------------------------
// food:        pounds each crew member eats per day
// healthCost:  crew health lost per day

export const rations = [
    { name: "Filling", description: "Three square meals of iguana on a stick. Keeps the crew strong.",
      food: 3, healthCost: 0 },
    { name: "Meager", description: "Small meals. The crew grumbles, but it stretches the food.",
      food: 2, healthCost: 2 },
    { name: "Bare bones", description: "A few bites of jerky a day. Nobody stays healthy on this for long.",
      food: 1, healthCost: 5 },
];

export const defaultRations = 1;

// ---- Brahmin --------------------------------------------------------------
// Percent of full speed with 0, 1, 2, and 3 or more brahmin.

export const brahminSpeedPercent = [0, 60, 80, 100];

// ---- Health ---------------------------------------------------------------
// Each crew member's health runs from 0 (dead) to 100.

export const maxHealth = 100;
export const dailyRecovery = 2;        // health gained each day, before costs
export const restRecovery = 8;         // health gained on a rest day instead
export const starvingCost = 12;        // lost each day with no food
export const dehydrationCost = 18;     // lost each day with no water

// The lowest health for each word: Good, Fair, Poor (below that: Very poor)
export const healthGood = 80;
export const healthFair = 55;
export const healthPoor = 30;

// ---- Conditions -----------------------------------------------------------
// cost:     health lost per day while someone has the condition
// recover:  chance in percent each day of getting over it (travel / resting)

export const injuryCost = 5;
export const injuryRecover = 6;
export const injuryRecoverResting = 25;

export const sicknessCost = 6;
export const sicknessRecover = 10;
export const sicknessRecoverResting = 30;

export const addictionCost = 2;
export const addictionRecover = 4;
export const addictionRecoverResting = 6;

// Chance each person falls sick on a given day, in tenths of a percent
// (10 = 1%). Added together when several apply.
export const sicknessChance = 25;
export const sicknessChanceBareBones = 10;
export const sicknessChanceGrueling = 10;
export const sicknessChanceDehydrated = 25;

// ---- Radiation ------------------------------------------------------------
// Rads build up from events and never wear off on their own; RadAway
// removes them. Health lost per day at each level of rad sickness:

export const radsMild = 200;           // rad sick from here...
export const radsMildCost = 1;
export const radsSevere = 400;
export const radsSevereCost = 3;
export const radsCritical = 600;
export const radsCriticalCost = 6;
export const radsFatal = 1000;         // ...and dead at this many

// ---- Sound ----------------------------------------------------------------
// Volumes in percent.

export const musicVolume = 60;
export const soundVolume = 80;
export const ambienceVolume = 45;     // rain, under the music (a share of soundVolume)

// ---- Towns and trading ----------------------------------------------------

// Selling a trade good gets you this percent of the town's price.
export const sellPercent = 80;

// Crates of trade goods each brahmin can haul.
export const cargoPerBrahmin = 10;

// Caps per point of wagon condition to have it repaired in town.
export const repairCost = 2;

// Caps per crew member to see a town doctor, and what the doctor does:
// heals this much health and cures injuries and sickness.
export const doctorCost = 20;
export const doctorHeal = 30;

// ---- S.P.E.C.I.A.L. -------------------------------------------------------

// Stats above or below this count for or against you.
export const specialAverage = 5;

// Each point of your Charisma above average takes this percent off store
// prices and adds it to what you get for selling (and the reverse below average).
export const charismaDiscount = 4;

// Each point of the crew's best Intelligence above average adds this much to
// a Stimpak's healing.
export const intelligenceHealBonus = 3;

// Each point of someone's Endurance above average lowers their daily chance
// of falling sick by this much (in tenths of a percent, like sicknessChance).
export const enduranceSicknessBonus = 1;

// ---- Medicine -------------------------------------------------------------

export const stimpakHeal = 25;         // also cures injuries
export const radawayRads = 250;        // rads removed per dose

// ---- Score ----------------------------------------------------------------

export const scorePerSurvivor = 100;
export const scorePerHealth = 1;       // per point of health, per survivor
export const scorePerBrahmin = 50;
export const scorePerSparePart = 20;
export const scorePerStimpak = 25;
export const scoreTargetDays = 35;     // each day faster than this...
export const scorePerDaySaved = 20;    // ...is worth this many points
