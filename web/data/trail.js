/*
 * THE ROUTE
 *
 * Every stop on the trail, in order, from the start to the destination.
 * Rename stops, rewrite their text, change distances, or add and remove stops.
 * Keep them in order of miles, first at 0 and last at the finish.
 *
 * Each stop has:
 *   name      shown on screen (keep it under about 20 characters)
 *   mile      how far from the start
 *   town      true for towns you can trade in, false for sights
 *   arrival   shown when the caravan arrives. Write as much as you like.
 *             Put \n where you want a line break, \n\n between paragraphs.
 *   art       which landmark picture shows on the horizon as you approach
 *             (the order of the pictures in assets/img/landmarks.png)
 *   greeters  optional: who's standing by the road when the caravan pulls in,
 *             from: trooper, mp, khan, legionary, vulpes, paladin, follower,
 *             prospector, caravaneer, wanderer, dog (drawn in extras_hd.png)
 *
 * Towns also have:
 *   supplies  supply prices in percent: 100 is normal, 130 is 30% dearer
 *   goods     the price of each trade good, in the order listed in market.js:
 *             hides, medicine, scrap, books, moonshine. 0 means the town
 *             doesn't trade in it. Selling gets you less (see rules.js).
 *             At New Vegas, anything left in the wagon sells at its prices.
 */

export const landmarks = [
    {
        name: "Shady Sands",
        greeters: ['trooper', 'caravaneer'],
        mile: 0,
        town: true,
        art: 0,
        arrival: "The capital of the New California Republic, grown from a walled farming village into the biggest city in the west.",
        supplies: 100,
        goods: [8, 30, 12, 20, 0],
    },
    {
        name: "Junktown",
        greeters: ['caravaneer', 'dog'],
        mile: 45,
        town: true,
        art: 10,
        arrival: "Junktown earned its name honestly: a wall of car hoods, fridge doors and sheet metal, and a gate that shuts at sundown.\n\nInside there's a casino, a doctor who asks few questions, and a sheriff who asks a great many. Traders swear the prices are fair. Traders swear a lot of things.",
        supplies: 105,
        goods: [9, 34, 8, 22, 10],
    },
    {
        name: "Necropolis",
        greeters: ['prospector'],
        mile: 95,
        town: false,
        art: 1,
        arrival: "The ruins of Necropolis, the old ghoul city, lie half-buried in sand. Most of the ghouls moved on long ago.\n\nThe few who stayed don't like visitors, and they aren't shy about saying so.",
    },
    {
        name: "Dayglow",
        greeters: ['follower'],
        mile: 135,
        town: true,
        art: 11,
        arrival: "The caravan detours down to the coast, where the ruins of San Diego still give off a faint green glow at night. Dayglow's ghouls don't mind; they rather like it.\n\nThe ghouls here are traders, and good ones. They'll take your caps, sell you RadAway at a fair price, and tell you, cheerfully, not to drink the water.",
        supplies: 115,
        goods: [12, 30, 20, 28, 14],
    },
    {
        name: "The Hub",
        greeters: ['caravaneer', 'follower'],
        mile: 170,
        town: true,
        art: 2,
        arrival: "The Hub, the oldest trading town in the west. Caravan houses have run their business from here since before the NCR had a flag.\n\nWater merchants, gun runners, and brahmin barons all haggle in the same dusty streets.",
        supplies: 110,
        goods: [10, 35, 10, 24, 12],
    },
    {
        name: "Baker",
        mile: 235,
        town: false,
        art: 3,
        arrival: "The ruins of Baker sit at the edge of a dry lake. The town's giant thermometer is still standing, its dial stuck at 134 degrees.\n\nNobody has ever checked whether it's broken.",
    },
    {
        name: "Mojave Outpost",
        greeters: ['trooper', 'mp'],
        mile: 300,
        town: true,
        art: 4,
        arrival: "A giant statue of two rangers shaking hands stands over the highway, marking the border of the Mojave.\n\nThe outpost is crowded with troopers, prospectors, and caravaneers who turned back. Some of them warn you about what's ahead.",
        supplies: 140,
        goods: [14, 60, 15, 26, 20],
    },
    {
        name: "Nipton",
        mile: 308,
        town: false,
        art: 12,
        arrival: "Smoke is still rising from Nipton when you roll in. The town hall is gutted, the houses burned to their frames, and there are crosses along the road into town.\n\nThe Legion was here. Nobody in your crew says much. You water the brahmin at the well and don't linger.",
    },
    {
        name: "Camp Searchlight",
        greeters: ['trooper'],
        mile: 317,
        town: false,
        art: 13,
        arrival: "Camp Searchlight was an NCR garrison until the Legion rolled barrels of radioactive waste into town. The soldiers who didn't run are still here, after a fashion: ghouls in rotting uniforms, walking their old patrols.\n\nThe Geiger counter starts to crackle a mile out. You keep to the highway, and keep moving.",
    },
    {
        name: "Novac",
        greeters: ['prospector', 'dog'],
        mile: 327,
        town: true,
        art: 9,
        arrival: "You smell Novac before you see it: hot tar and motel bleach. Then Dinky the Dinosaur rises over the rooftops, green and grinning, leaning on the MOTEL sign like he owns the place.\n\nThe sign out front used to say NO VACANCY. Now it just says NO VAC, and the town took the name. There's a gift shop in Dinky's belly, and a sniper in his mouth.",
        supplies: 130,
        goods: [16, 58, 18, 30, 22],
    },
    {
        name: "Primm",
        greeters: ['mp', 'trooper'],
        mile: 345,
        town: true,
        art: 5,
        arrival: "Primm was built for gamblers passing through. Now its hotels hold whoever can defend them.\n\nA rusted roller coaster twists around the Bison Steve Hotel, and the townsfolk watch the road for escaped convicts.",
        supplies: 125,
        goods: [16, 45, 20, 30, 24],
    },
    {
        name: "Goodsprings",
        greeters: ['prospector', 'dog'],
        mile: 362,
        town: true,
        art: 8,
        arrival: "Goodsprings is a handful of houses tucked into the hills west of the Long 15: a general store, the Prospector Saloon, and a spring that never quite runs dry.\n\nThe locals look you over from the saloon porch. Out here, strangers are either customers or trouble.",
        supplies: 115,
        goods: [18, 55, 16, 34, 18],
    },
    {
        name: "Sloan",
        mile: 385,
        town: false,
        art: 6,
        arrival: "The quarry town of Sloan is quiet. The crusher hasn't run since something moved into the quarry, and the workers sit outside the mess hall with nothing to do but watch the road.\n\nSmart travelers keep their voices down and their wheels on the road.",
    },
    {
        name: "New Vegas",
        mile: 420,
        town: true,
        art: 7,
        arrival: "The lights of the Strip rise out of the desert, still glowing after two hundred years.\n\nYou roll your wagon through the gates of Freeside with whatever you have left. You made it to New Vegas.",
        supplies: 150,
        goods: [24, 50, 18, 48, 30],
    },
];
