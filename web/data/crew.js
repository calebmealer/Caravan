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
// assets/img/crew_hd.png and portraits_hd.png, in this same order (drawn by
// tools/make_caravan_art.py and tools/make_hud_art.py).
//
// THE ROSTER: the first person is always you. At Shady Sands you hire
// hireCount of the others. Each can have:
//   radResist  0 to 1: how much of any radiation they shrug off (ghouls)
//   epilogue   what became of them, shown at New Vegas if they made it
//   epilogueDead  shown if they died on the road
//   epilogueIf    more lines added when the journey remembers something
//                 (a memory set in events.txt with "sets:"). Add with: "Name"
//                 for a line about someone else, shown only if they made it too,
//                 and without: "memory" for a line that another memory rules out
//   epiloguePlace a stop pictured beside the ending (only if the memory named
//                 in epiloguePlaceIf is set, when there is one)
// Their own backstory events are in events.txt, marked "crew: Name".

export const roster = [
    //                                                                     S  P  E  C  I  A  L
    { name: "Marlow", description: "That's you. Caravan master, and the one who gets blamed.", special: [5, 5, 5, 6, 6, 5, 6] },

    { name: "Juno", description: "Scout. Spots trouble a mile off, then heads right for it.", special: [4, 9, 5, 3, 5, 8, 6],
      role: "Scout",
      epilogue: "Juno signed on as a scout for the Crimson Caravan Company, and within a year she was the one they sent when nobody else could find the road. She never covered her wrist again.",
      epilogueDead: "Juno was buried where she fell, facing east. Somewhere in the Mojave, the Vipers still tell stories about the girl who walked away.",
      epilogueIf: [
          { memory: "juno_told", text: "You were the first person she ever told about the Vipers. You weren't the last." },
          { memory: "juno_quiet", text: "She never did tell you where the ink came from. She never had to." },
          { memory: "juno_fought", text: "No Viper ever marked a caravan she rode with again. Word got around about the last ones who tried." },
          { memory: "juno_parley", text: "The Vipers let her caravans pass after that. Nobody ever learned what she'd said to them, and she never offered." },
          { memory: "left_together", with: "Kasi", text: "Whenever she came off the road she ate at Kasi's table, on the seat nearest the window, with her sleeves rolled up." },
          { memory: "cutter_saved", text: "Cutter took work mucking the Crimson Caravan stables. Juno pretended not to check on him every morning. He pretended not to notice." },
          { memory: "cutter_sent", text: "Every few months, a snake scratched into a fence post somewhere along her route told her Cutter was still alive." },
          { memory: "cutter_turned", text: "She never heard from Cutter again. Some nights she sat up late on the edge of Freeside, watching the road west." },
      ] },

    { name: "Big Tom", description: "Brahmin driver. Talks to the brahmin more than to people.", special: [9, 4, 9, 4, 3, 4, 7],
      role: "Driver",
      epilogue: "Big Tom drove caravans out of New Vegas for years, and every greenhorn driver in the Mojave learned to talk to their brahmin from him.",
      epilogueDead: "Big Tom never got to live by his spring. The brahmin wouldn't pull for anyone else for a week.",
      epilogueIf: [
          { memory: "tom_told", text: "He kept a place set for Rosa wherever he ate. Nobody asked twice." },
          { memory: "tom_bonus", text: "You paid him his bonus in Vegas, like you promised. Clementine had been holding you to it the whole way." },
          { memory: "juno_tom", text: "He kept Juno's rock, the one with the map scratched on it, on the wagon seat for the rest of his driving days." },
          { memory: "tom_fenn", with: "Fenn", text: "Once a year a postcard came for him with a one-headed cow on it and no return address. He kept them where Clementine couldn't see." },
          { memory: "tom_land", text: "He bought the land by the dry spring outside Goodsprings. By the second winter it was running again, and people came from Primm to see a ranch with water on it." },
          { memory: "tom_waits", text: "By the time he had his wages, the spring had another man's name on it. He drove past it for years, and never said a word about it." },
          { memory: "clementine_saved", text: "Clementine lived to a great old age, both of her, and bossed every brahmin she ever shared a yoke with." },
          { memory: "clementine_lost", text: "He named the next calf he raised Clementine. Both heads." },
      ],
      epiloguePlace: "Goodsprings", epiloguePlaceIf: "tom_land" },

    { name: "Doc Ines", description: "Medic. Trained by the Followers of the Apocalypse.", special: [3, 6, 5, 6, 9, 5, 6],
      role: "Medic",
      epilogue: "Doc Ines set up a clinic in a Freeside storefront, charging what people could pay, which was usually nothing.",
      epilogueDead: "Doc Ines was buried with her satchel. Whatever was in it went into the ground with her.",
      epilogueIf: [
          { memory: "ines_returned", text: "She walked into the Old Mormon Fort and put the Followers' notes on Julie Farkas's desk. They made her wait three days. Then they gave her back her coat, and their blessing for the storefront." },
          { memory: "ines_sold", text: "The notes turned up years later in a company doctor's office in the Hub, where they saved more lives than the Followers ever could have. Ines never learned that, and never forgave herself." },
          { memory: "ines_kasi", with: "Kasi", text: "Every Sunday a pot of something came over from Kasi's kitchen for the people in the waiting room. Neither of them ever called it penance." },
          { memory: "notes_copied", without: "ines_returned", text: "Colm's copy of the notes, in a scribe's small careful hand, reached the Old Mormon Fort in the end. The Followers never asked how." },
          { memory: "ines_mercy", text: "A thin man from the Hub came to her clinic one day, clean for a year, to say thank you." },
      ] },

    { name: "Rook", description: "Gunhand. Ex-NCR trooper who won't say why he left.", special: [7, 7, 7, 3, 4, 7, 5],
      role: "Gunhand",
      epilogue: "Rook took caravan guard work out of New Vegas and was good at it. He never wore a helmet again.",
      epilogueDead: "Rook was buried with his dog tags on. Nobody had the heart to take them.",
      epilogueIf: [
          { memory: "rook_found", text: "He went back to Searchlight once a year, on the day the barrels came, and left something on the flagpole." },
          { memory: "rook_pardoned", text: "The torn warrant stayed in his pocket until the paper wore through." },
          { memory: "rook_hidden", text: "The lieutenant's silence held. Rook never forgot what it cost, or who paid it." },
          { memory: "rook_surrenders", text: "He kept his word: when the job was done he walked into the Mojave Outpost and turned himself in. The court-martial heard about Alvarez, and about the barrels. He got two years, and served them, and came out lighter." },
          { memory: "rook_fenn", text: "Some nights he thought about what Fenn had told him: that Alvarez knew him, some days. It was enough to sleep on." },
          { memory: "kasi_rook_peace", with: "Kasi", text: "Kasi always kept a stool for him, at the end of the counter, where he could see the door." },
      ] },

    { name: "Fenn", description: "Ghoul prospector out of Necropolis. Remembers the bombs, and what gas cost before them.",
      special: [5, 6, 6, 5, 6, 4, 8], role: "Prospector", radResist: 0.5, perk: "Ghoul: shrugs off half of any radiation.",
      epilogue: "Fenn took a room in Freeside and told anyone who'd listen what everything used to cost. Most of them didn't believe him.",
      epilogueDead: "Fenn, who had outlived the whole world once, didn't outlive the road to Vegas. His prospector's pan hangs over the Necropolis sewer entrance now.",
      epilogueIf: [
          { memory: "fenn_note", text: "In the spring he set out north with June's note in his coat, looking for a Vault-Tec shelter in the mountains. Nobody in Vegas saw him again. The people who knew him like to think he found her." },
          { memory: "fenn_bound", text: "He kept a length of rope by his bedroll after that, just in case. He never needed it." },
          { memory: "fenn_steady", text: "He never lost his name again. He said it was because somebody had sat up with him, once." },
      ] },

    { name: "Kasi", description: "Walked out on the Great Khans. Can cook anything, and has.", special: [6, 5, 6, 5, 7, 6, 5],
      role: "Cook",
      epilogue: "Kasi cooked for a Freeside soup kitchen for a while, and then for a casino, and then she didn't have to cook for anybody but herself.",
      epilogueDead: "Kasi's tin of spices went to whoever did the cooking after her. None of them could make it taste the way she did.",
      epilogueIf: [
          { memory: "kasi_diner", text: "So she opened her diner at the edge of Freeside: a counter, eight stools, coffee, no chems. There was always a line." },
          { memory: "kasi_rook", with: "Rook", without: "kasi_rook_peace", text: "She and Rook never did make peace. They made room, which she said was more than the NCR ever managed." },
          { memory: "kasi_free", text: "The Khans left her alone. Jessup came in once a month and ordered the special, and tipped." },
      ] },

    { name: "Dutch", description: "Walked out of the NCR prison when the Powder Gangers took it. Knows dynamite. Says he's reformed.",
      special: [8, 5, 7, 4, 5, 5, 6], role: "Blaster",
      epilogue: "Dutch found work blasting new wells for homesteaders around the Mojave, and never once used his skills on anything that didn't need a hole in it.",
      epilogueDead: "Dutch died a free man, which he said was more than he'd been promised. The number on his jacket was never claimed.",
      epilogueIf: [
          { memory: "dutch_clean", text: "Joe Cobb never did get his blaster back." },
          { memory: "dutch_trusted", text: "The wanted posters stopped going up after a while. Someone at the NCR had noticed the ink." },
          { memory: "warned_goodsprings", text: "Goodsprings held when the Powder Gangers came, because it had been warned. They put Dutch's name on the wall at the Prospector Saloon." },
          { memory: "two_warrants", with: "Rook", text: "Once a year he and Rook split a bottle somewhere the Republic wasn't looking, and never said what for." },
          { memory: "dutch_juno", with: "Juno", text: "When a job needed one stick in exactly the right place, he sent word for Juno to come and say where." },
          { memory: "dutch_doubted", text: "Some of the crew never quite trusted him, and he never quite blamed them." },
      ] },

    { name: "Colm", description: "Brotherhood of Steel initiate who washed out at the Glow. Reads anything with words on it.",
      special: [4, 6, 4, 5, 9, 5, 7], role: "Scribe",
      epilogue: "Colm set up a stall in Freeside fixing radios and Pip-Boys, and read every book anyone would trade him.",
      epilogueDead: "Colm was buried with his glasses on, so he could read whatever there is to read on the other side.",
      epilogueIf: [
          { memory: "colm_tinkered", text: "The wagon he mended with two-hundred-year-old parts is still on the Long 15. The axle will outlast the road." },
          { memory: "colm_rejoined", text: "He didn't keep the stall long. He walked back to Hidden Valley and took his trial again. This time he didn't run." },
          { memory: "colm_honored", text: "The RobCo crate earned him a place among the Mojave chapter's scribes, and a desk of his own." },
          { memory: "fenn_account", text: "The Fenn Account, forty pages on the world before the War in one man's own words, is the most-borrowed thing he ever wrote down." },
          { memory: "colm_free", text: "The Brotherhood never came looking. He decided that was its own kind of answer." },
      ] },
];

// How many hired hands you pick at the start, and who comes along if nobody picks
// (a journey started some other way, or a save from before there was a choice)
export const hireCount = 4;
export const defaultCrew = ["Marlow", "Juno", "Big Tom", "Doc Ines", "Rook"];

// Hiring, at Shady Sands
export const hireHeading = "Hire Your Crew";
export const hirePrompt = "Pick {n} hands for the road.";
export const hirePicked = "{n} of {total} hired";
export const hireDone = "These four";

// ---- The road behind ------------------------------------------------------
// After the crew's own endings, one last page about the people the caravan met on the
// way: a line for each thing the journey remembers (a memory set in events.txt with
// "sets:"), in this order; without: "memory" leaves a line out when that happened
// too. The page is left out if none of them happened.
export const afterwordHeading = "The Road Behind";
export const afterword = [
    { memory: "nipton_survivors", text: "The woman and her boy from the Nipton cellar reached the Outpost on foot, and then the Hub. He still has the other star cap. He tells people a caravan gave it to him." },
    { memory: "met_vulpes", text: "You told people what you saw at Nipton, the way the man in the dog-pelt hood asked. You were never sure whether that was courage or obedience." },
    { memory: "edwards_report", text: "Private Edwards's report reached the Mojave Outpost in your handwriting. Eleven names went up on a wall there. His was not one of them; he wouldn't let you write it." },
    { memory: "helped_boxcars", text: "The man with the broken legs was still in the Nipton store when the NCR came through. He told them a caravan had been kinder to him than he'd earned." },
    { memory: "lottery_ticket", text: "You kept the lottery ticket. You never could decide whether it was lucky." },
    { memory: "fixed_pump", text: "The homestead east of the Hub has a green garden again. There's a strip of brahmin harness nailed over the door, for luck." },
    { memory: "helped_homestead", without: "fixed_pump", text: "The family from the dry homestead made it to kin in the Hub, on the water you left them. The children still talk about the wagon with the bear on it." },
    { memory: "carried_letter", text: "The conscript's letter reached Shady Sands that winter. His mother read it at the kitchen table, twice, and then went on reading it for years." },
    { memory: "kept_parcel", text: "Captain Ortega's parcel never arrived. Somewhere on the Long 15 a quartermaster is still explaining that to somebody." },
    { memory: "knows_ortega", text: "Captain Ortega was promoted the following spring. You sent him a card. He didn't write back." },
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
