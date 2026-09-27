/*
 * THE CREW
 *
 * Who's in the caravan, and everything the game says about their health.
 * All placeholders: rename, rewrite, and re-flavor freely.
 *
 * Anywhere you see {name}, the game puts in the crew member's name.
 */

// ---- The crew -------------------------------------------------------------
// The first person is you, the caravan master. If you die, the run is over.
// Keep names short (about 10 characters) and descriptions to a sentence or two.
//
// S.P.E.C.I.A.L. runs from 1 to 10 for each stat, in this order:
//   Strength, Perception, Endurance, Charisma, Intelligence, Agility, Luck
// Like a new Fallout character, each person has 40 points in total, but
// that's just a guideline.
//
// What the stats do:
//   - Events can have choices that need a stat, like [CHA 7]. The choice
//     unlocks if anyone in the crew has it, and that person is the one the
//     event names.
//   - Your Charisma (the first person's) lowers store prices.
//   - The crew's best Intelligence makes Stimpaks heal more.
//   - Each person's Endurance makes them less likely to fall sick.
//
// The pictures: each person's walking figure and portrait are in
// assets/img/crew.png and portraits.png, in this same order.

export const members = [
    //                                                                     S  P  E  C  I  A  L
    { name: "Marlow", description: "That's you. Caravan master, and the one who gets blamed.", special: [5, 5, 5, 8, 6, 5, 6] },
    { name: "Juno", description: "Scout. Spots trouble a mile off, then heads right for it.", special: [4, 9, 5, 3, 5, 8, 6] },
    { name: "Big Tom", description: "Brahmin driver. Talks to the brahmin more than to people.", special: [9, 4, 9, 4, 3, 4, 7] },
    { name: "Doc Ines", description: "Medic. Trained by the Followers of the Apocalypse.", special: [3, 6, 5, 6, 9, 5, 6] },
    { name: "Rook", description: "Gunhand. Ex-NCR trooper who won't say why he left.", special: [7, 7, 7, 3, 4, 7, 5] },
];

export const specialNames = ["Strength", "Perception", "Endurance", "Charisma", "Intelligence", "Agility", "Luck"];
export const specialLetters = ["S", "P", "E", "C", "I", "A", "L"];

// ---- Conditions -----------------------------------------------------------
// Short names shown on the crew cards and crew screen.

export const conditionNames = {
    injured: "Injured", sick: "Sick", dehydrated: "Thirsty", addicted: "Addicted", radSick: "Rad sick",
};

export const healthy = "No problems";

// Shown as banners on the trail when someone comes down with something
export const fellSick = "{name} has come down with a fever.";
export const gotRadSick = "{name} is showing signs of rad sickness.";

// Summary lines after an event
export const nowInjured = "{name} is injured";
export const nowSick = "{name} is sick";
export const nowAddicted = "{name} is hooked on chems";

// ---- Speech bubbles ---------------------------------------------------------
// While the caravan travels, crew members sometimes say something over their
// heads, picked at random from the list that fits them. Keep lines short.

export const say = {
    sick: ["*cough*", "*cough cough*", "Ugh...", "I feel awful."],
    injured: ["Ow...", "My leg...", "Hurts to walk."],
    thirsty: ["Water...", "So thirsty..."],
    hungry: ["So hungry...", "*stomach growls*"],
    addicted: ["Need Jet...", "Just one hit..."],
    radSick: ["*retch*", "I'm glowing..."],
    weak: ["Need to rest...", "Can't go on..."],
    fine: [
        "Vegas, baby!", "Nice day for it.", "Keep moving.", "Watch for raiders.", "Hot out here.",
        "Smell that? Rads.", "Any water left?", "Patrolling...",
    ],
};

// What a crew member with nothing wrong says about the day's weather, most of the time
export const sayWeather = {
    rain: ["Rain! Actual rain!", "Open your mouth!", "Wagon's leaking.", "Smells like wet dirt.", "Watch the mud."],
    dust: ["Can't see a thing.", "*cough* Dust...", "Bandana up.", "Grit in my teeth.", "Stay close!"],
    radstorm: ["Geiger's going nuts.", "Don't drink the rain!", "Sky's gone green...", "Cover up!"],
    heat: ["It's an oven.", "Save the water.", "Sun's cooking me.", "Hottest day yet."],
    wet: ["Mind the puddles.", "Road's still wet.", "Smells clean, for once."],
};

// ---- Deaths ---------------------------------------------------------------
// How each cause of death is announced, Oregon Trail style.

export const deaths = {
    exhaustion: "{name} has died of exhaustion.",
    starvation: "{name} has starved to death.",
    thirst: "{name} has died of thirst.",
    wounds: "{name} has died of infected wounds.",
    sickness: "{name} has died of a fever.",
    radiation: "{name} has died of radiation poisoning.",
    withdrawal: "{name} has died of chem withdrawal.",
    violence: "{name} didn't survive.",
};

// After a death, one of these is picked at random.
export const burials = [
    "You bury {name} beside the road, under a cairn of rocks and a rusted hubcap.",
    "The crew scratches {name}'s name into a road sign, and the caravan moves on.",
    "There's no time for a proper grave. You wrap {name} in a tarp and say a few words.",
    "You leave {name} beneath a Joshua tree, with a bottle of Sunset Sarsaparilla for the road.",
];

export const deathHeading = "Rest in Peace";
