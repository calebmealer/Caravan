/*
 * EVENT PICTURES
 *
 * The small scenes shown above an event's text. An event picks one with a line
 * right under its title in events.txt, like "picture: raiders". Events without
 * one show "road".
 *
 * Each picture is a strip of the trail (200 wide, 60 tall) built from the game's
 * own art. Describe it with:
 *   time:     time of day, 0-100: 8 dawn, 35 morning, 50 noon, 72 sunset, 90 night
 *   region:   california, highway, mojave, or vegas to force the scenery; leave it out to
 *             use wherever the caravan is
 *   view:     how far along the scenery to look (any number); changes what's behind
 *   effects:  any of dust, radstorm, heat, rain, puddles, glow, tracks, tilt, saucer,
 *             pond, crates, smoke, stealth, lightning
 *   smokeX, smokeY: with smoke, where the plume rises from (it drifts off to the right)
 *   weather:  false to keep the day's weather out of this picture. Otherwise, an
 *             event on a rainy (or dusty, radstorm, or heat wave) day shows that
 *             weather too, unless the picture already has weather of its own
 *   actors:   who's in it. Each has:
 *     who:    raider, viper, jackal, fiend, powderGanger, superMutant, ghoul,
 *             marlow, juno, tom, ines, rook (the crew in those places: marlow is always
 *             you, the others are whoever you hired, in order), subject (in a crew
 *             member's own story, that person), partner (in a scene for two hands, the
 *             one on its "with:" line), trooper, mp, khan, legionary, vulpes, paladin,
 *             follower, prospector, caravaneer, wanderer, dog,
 *             gecko, molerat, bighorner, radscorpion, cazador,
 *             deathclaw, mrHandy, securitron,
 *             wagon, rivalWagon (another outfit's, in teal and gold), brahmin, fire, rock,
 *             boulder, car,
 *             and props to stand people by: tree, table, tent, shack, house, windmill,
 *             sandbags, well, screen (a picture-house screen and seats), barrels, stall,
 *             bunting
 *     pose:   people: walk, stand, aim, fire, down (crew: walk, stand, sit, aim; troopers,
 *             traders and other passers-by can sit too)
 *             wagon: stand, worn, broken, parked (at camp, unhitched); rivalWagon: stand, parked
 *             creatures: move, attack, dead (deathclaw: stand, prowl, attack, roar; mrHandy: hover, attack, broken, serve; securitron: stand, attack, wave); brahmin: walk, graze, stand, rest
 *     x:      across the picture, 0 (left) to 200 (right)
 *     y:      where their feet are; 56 is the front of the road, smaller is farther back
 *     flip:   true to face left (everyone faces right unless flipped)
 *     stealthy: with the stealth effect, this one is barely visible
 *     load:   for a brahmin, what it carries: 0 barrels, 1 crates, 2 hay, 3 sacks
 *             with a lantern, 4 a mixed pile (leave it out to pick one; false for none)
 *     hide:   for a brahmin, its color: 0 red, 1 brown, 2 pink (leave it out to pick one)
 */

export const pictures = {
    road: {
        time: 35,
        actors: [
            { who: 'marlow', pose: 'walk', x: 44 },
            { who: 'wagon', pose: 'walk', x: 92, y: 52 },
            { who: 'brahmin', pose: 'walk', x: 146, y: 52 },
        ],
    },
    raiders: {
        time: 40,
        actors: [
            { who: 'wagon', x: 52, y: 52 },
            { who: 'rook', pose: 'aim', x: 96 },
            { who: 'raider', pose: 'aim', x: 150, y: 48, flip: true },
            { who: 'boulder', x: 150, y: 52 },
            { who: 'raider', pose: 'fire', x: 180, y: 55, flip: true },
        ],
    },
    powderGangers: {
        time: 45,
        effects: ['smoke'],
        smokeX: 112,
        actors: [
            { who: 'wagon', x: 50, y: 52 },
            { who: 'powderGanger', pose: 'fire', x: 150, flip: true },
            { who: 'powderGanger', pose: 'aim', x: 176, y: 52, flip: true },
        ],
    },
    radscorpions: {
        time: 30,
        actors: [
            { who: 'juno', pose: 'aim', x: 70 },
            { who: 'radscorpion', pose: 'attack', x: 124, flip: true },
            { who: 'radscorpion', pose: 'move', x: 168, y: 51, flip: true },
        ],
    },
    radstorm: {
        time: 40,
        effects: ['radstorm'],
        actors: [
            { who: 'ines', pose: 'stand', x: 50 },
            { who: 'wagon', x: 98, y: 52 },
            { who: 'brahmin', pose: 'stand', x: 150, y: 52 },
        ],
    },
    spring: {
        time: 30,
        effects: ['pond'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 56 },
            { who: 'ines', pose: 'stand', x: 140, flip: true },
            { who: 'brahmin', pose: 'graze', x: 176, y: 50, flip: true },
        ],
    },
    brokenWagon: {
        time: 45,
        effects: ['tilt', 'crates'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 36 },
            { who: 'wagon', pose: 'broken', x: 84, y: 53 },
            { who: 'tom', pose: 'stand', x: 160, flip: true },
        ],
    },
    brahmin: {
        time: 30,
        actors: [
            { who: 'tom', pose: 'stand', x: 56 },
            { who: 'brahmin', pose: 'graze', x: 104 },
            { who: 'brahmin', pose: 'stand', x: 150, y: 51 },
        ],
    },
    nightThieves: {
        time: 90,
        actors: [
            { who: 'fire', x: 70 },
            { who: 'brahmin', pose: 'rest', x: 130, y: 52 },
            { who: 'raider', pose: 'walk', x: 176, y: 50, flip: true },
        ],
    },
    traveler: {
        time: 35,
        actors: [
            { who: 'marlow', pose: 'stand', x: 64 },
            { who: 'wanderer', pose: 'walk', x: 132, flip: true },
            { who: 'dog', pose: 'walk', x: 158, y: 57, flip: true },
        ],
    },
    trader: {
        time: 40,
        effects: ['crates'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 60 },
            { who: 'caravaneer', pose: 'stand', x: 100, flip: true },
            { who: 'brahmin', pose: 'stand', x: 160, y: 51, flip: true },
        ],
    },
    ncr: {
        time: 40,
        actors: [
            { who: 'marlow', pose: 'stand', x: 64 },
            { who: 'trooper', pose: 'stand', x: 128, flip: true },
            { who: 'trooper', pose: 'stand', x: 152, y: 52, flip: true },
        ],
    },
    boxcars: {
        time: 60,
        effects: ['crates'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 62 },
            { who: 'powderGanger', pose: 'down', x: 128, y: 55, flip: true },
        ],
    },
    nightVisitor: {
        time: 90,
        actors: [
            { who: 'marlow', pose: 'stand', x: 60 },
            { who: 'fire', x: 86 },
            { who: 'powderGanger', pose: 'walk', x: 140, flip: true },
            { who: 'wagon', pose: 'parked', x: 30, y: 48 },
        ],
    },
    nipton: {
        time: 64,
        effects: ['smoke'],
        smokeX: 94,
        smokeY: 34,
        actors: [
            { who: 'marlow', pose: 'stand', x: 70 },
            { who: 'vulpes', pose: 'stand', x: 132, flip: true },
            { who: 'legionary', pose: 'stand', x: 164, y: 52, flip: true },
        ],
    },
    legion: {
        time: 72,
        actors: [
            { who: 'vulpes', pose: 'stand', x: 124, flip: true },
            { who: 'legionary', pose: 'aim', x: 160, y: 51, flip: true },
            { who: 'boulder', x: 70, y: 54 },
        ],
    },
    molerats: {
        time: 35,
        actors: [
            { who: 'tom', pose: 'stand', x: 56 },
            { who: 'molerat', pose: 'move', x: 118, flip: true },
            { who: 'molerat', pose: 'attack', x: 156, y: 52, flip: true },
        ],
    },
    geckos: {
        time: 35,
        actors: [
            { who: 'juno', pose: 'aim', x: 56 },
            { who: 'gecko', pose: 'move', x: 108, flip: true },
            { who: 'gecko', pose: 'attack', x: 140, y: 54, flip: true },
            { who: 'gecko', pose: 'move', x: 172, y: 50, flip: true },
        ],
    },
    wreck: {
        time: 55,
        effects: ['smoke', 'crates'],
        smokeX: 144,
        smokeY: 46,
        actors: [
            { who: 'car', x: 150, y: 54 },
            { who: 'rock', x: 40, y: 54 },
        ],
    },
    heat: {
        time: 50,
        effects: ['heat'],
        actors: [
            { who: 'ines', pose: 'stand', x: 60 },
            { who: 'marlow', pose: 'stand', x: 84 },
            { who: 'wagon', x: 140, y: 51 },
        ],
    },
    chems: {
        time: 60,
        effects: ['crates'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 64 },
            { who: 'fiend', pose: 'stand', x: 104, flip: true },
        ],
    },
    cazadors: {
        time: 45,
        actors: [
            { who: 'juno', pose: 'stand', x: 56 },
            { who: 'cazador', pose: 'attack', x: 118, y: 40, flip: true },
            { who: 'cazador', pose: 'move', x: 160, y: 34, flip: true },
        ],
    },
    ghouls: {
        time: 78,
        actors: [
            { who: 'rook', pose: 'aim', x: 48 },
            { who: 'ghoul', pose: 'run', x: 110, flip: true },
            { who: 'ghoul', pose: 'aim', x: 140, y: 52, flip: true },
            { who: 'ghoul', pose: 'run', x: 172, y: 50, flip: true },
        ],
    },
    dustStorm: {
        time: 45,
        effects: ['dust'],
        actors: [
            { who: 'wagon', x: 88, y: 52 },
            { who: 'brahmin', pose: 'walk', x: 140, y: 52 },
        ],
    },
    tracks: {
        time: 35,
        effects: ['tracks'],
        actors: [
            { who: 'juno', pose: 'stand', x: 44 },
        ],
    },
    rubble: {
        time: 40,
        effects: ['crates'],
        actors: [
            { who: 'wagon', x: 60, y: 52 },
            { who: 'boulder', x: 140, y: 54 },
            { who: 'rock', x: 176, y: 55 },
        ],
    },
    khans: {
        time: 60,
        actors: [
            { who: 'marlow', pose: 'stand', x: 60 },
            { who: 'khan', pose: 'stand', x: 128, flip: true },
            { who: 'khan', pose: 'aim', x: 158, y: 51, flip: true },
        ],
    },
    glowing: {
        time: 85,
        effects: ['glow'],
        glowX: 128,
        actors: [
            { who: 'rook', pose: 'stand', x: 56 },
            { who: 'ghoul', pose: 'walk', x: 128, flip: true },
        ],
    },
    camp: {
        time: 90,
        actors: [
            { who: 'marlow', pose: 'stand', x: 76 },
            { who: 'fire', x: 100 },
            { who: 'ines', pose: 'stand', x: 126, flip: true },
            { who: 'wagon', pose: 'parked', x: 170, y: 48 },
        ],
    },
    doctor: {
        time: 40,
        effects: ['crates'],
        actors: [
            { who: 'follower', pose: 'stand', x: 84 },
            { who: 'tom', pose: 'stand', x: 116, flip: true },
        ],
    },
    mutants: {
        time: 40,
        actors: [
            { who: 'rook', pose: 'aim', x: 48 },
            { who: 'superMutant', pose: 'walk', x: 132, flip: true },
            { who: 'superMutant', pose: 'aim', x: 168, y: 52, flip: true },
        ],
    },
    nightkin: {
        time: 88,
        effects: ['stealth'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 56 },
            { who: 'superMutant', pose: 'walk', x: 134, flip: true, stealthy: true },
        ],
    },
    vipers: {
        time: 40,
        actors: [
            { who: 'marlow', pose: 'aim', x: 50 },
            { who: 'viper', pose: 'aim', x: 138, y: 49, flip: true },
            { who: 'rock', x: 138, y: 53 },
            { who: 'viper', pose: 'run', x: 176, flip: true },
        ],
    },
    jackals: {
        time: 55,
        actors: [
            { who: 'wagon', x: 52, y: 52 },
            { who: 'jackal', pose: 'stand', x: 130, flip: true },
            { who: 'jackal', pose: 'aim', x: 160, y: 52, flip: true },
        ],
    },
    fiends: {
        time: 74,
        actors: [
            { who: 'marlow', pose: 'aim', x: 50 },
            { who: 'fiend', pose: 'fire', x: 138, flip: true },
            { who: 'fiend', pose: 'aim', x: 168, y: 51, flip: true },
        ],
    },
    tollbooth: {
        time: 45,
        actors: [
            { who: 'wagon', x: 50, y: 52 },
            { who: 'raider', pose: 'aim', x: 140, y: 49, flip: true },
            { who: 'car', x: 140, y: 53 },
        ],
    },
    saucer: {
        time: 88,
        effects: ['saucer', 'smoke'],
        smokeX: 150,
        actors: [
            { who: 'marlow', pose: 'stand', x: 76 },
            { who: 'juno', pose: 'stand', x: 96 },
        ],
    },
    strange: {
        time: 62,
        effects: ['lightning'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 84, flip: true },
            { who: 'juno', pose: 'stand', x: 108 },
        ],
    },
    ghoulTraders: {
        time: 40,
        effects: ['crates'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 60 },
            { who: 'ghoul', pose: 'stand', x: 104, flip: true },
            { who: 'brahmin', pose: 'stand', x: 154, y: 51, flip: true },
        ],
    },
    deathclaw: {
        time: 62,
        actors: [
            { who: 'juno', pose: 'stand', x: 48 },
            { who: 'marlow', pose: 'stand', x: 70, y: 54 },
            { who: 'deathclaw', pose: 'roar', x: 146, y: 55, flip: true },
        ],
    },
    robot: {
        time: 40,
        view: 120,
        actors: [
            { who: 'marlow', pose: 'stand', x: 60 },
            { who: 'mrHandy', pose: 'broken', x: 110, y: 54, flip: true },
            { who: 'wagon', x: 164, y: 51, flip: true },
        ],
    },
    // An old prospector with a map to sell
    prospector: {
        time: 45,
        actors: [
            { who: 'wagon', x: 44, y: 51 },
            { who: 'marlow', pose: 'stand', x: 96 },
            { who: 'prospector', pose: 'stand', x: 128, flip: true },
        ],
    },
    // A hand of Caravan by a roadside fire
    cards: {
        time: 78,
        effects: ['crates'],
        actors: [
            { who: 'marlow', pose: 'sit', x: 84, y: 55 },
            { who: 'fire', x: 110, y: 57 },
            { who: 'caravaneer', pose: 'sit', x: 136, y: 55, flip: true },
            { who: 'brahmin', pose: 'rest', x: 178, y: 50, flip: true },
        ],
    },
    // For the crew's own stories: 'subject' is whoever the story is about.
    // Night by the fire: you and them, sitting up late
    fireside: {
        time: 90,
        actors: [
            { who: 'wagon', pose: 'parked', x: 44, y: 49 },
            { who: 'marlow', pose: 'sit', x: 86, y: 55 },
            { who: 'fire', x: 112, y: 57 },
            { who: 'subject', pose: 'sit', x: 138, y: 55, flip: true },
            { who: 'brahmin', pose: 'rest', x: 178, y: 50, flip: true },
        ],
    },
    // On the road by day: them stopped, talking, the caravan waiting
    roadside: {
        time: 38,
        actors: [
            { who: 'marlow', pose: 'stand', x: 60 },
            { who: 'subject', pose: 'stand', x: 88, flip: true },
            { who: 'wagon', x: 140, y: 51 },
        ],
    },
    // At dusk, them standing apart, looking off down the road
    dusk: {
        time: 70,
        actors: [
            { who: 'wagon', x: 52, y: 51 },
            { who: 'subject', pose: 'stand', x: 150 },
        ],
    },
    // A Brotherhood of Steel patrol in power armor
    brotherhood: {
        time: 50,
        effects: ['dust'],
        weather: false,
        actors: [
            { who: 'marlow', pose: 'stand', x: 52 },
            { who: 'paladin', pose: 'aim', x: 122, y: 55, flip: true },
            { who: 'paladin', pose: 'stand', x: 156, y: 51, flip: true },
        ],
    },
    // An NCR checkpoint across the highway
    checkpoint: {
        time: 45,
        actors: [
            { who: 'wagon', x: 40, y: 51 },
            { who: 'marlow', pose: 'stand', x: 88 },
            { who: 'mp', pose: 'stand', x: 124, flip: true },
            { who: 'car', x: 160, y: 55 },
            { who: 'trooper', pose: 'stand', x: 176, y: 51, flip: true },
        ],
    },
    rain: {
        time: 40,
        effects: ['rain', 'puddles'],
        actors: [
            { who: 'marlow', pose: 'walk', x: 40 },
            { who: 'wagon', pose: 'walk', x: 96, y: 52 },
            { who: 'brahmin', pose: 'walk', x: 150, y: 52 },
            { who: 'juno', pose: 'walk', x: 188, y: 55 },
        ],
    },
    securitron: {
        time: 82,
        region: 'vegas',
        actors: [
            { who: 'marlow', pose: 'stand', x: 64 },
            { who: 'securitron', x: 126, flip: true },
        ],
    },

    // ---- The road through New California ----
    // A tax clerk and his guard, with the wagon pulled over
    taxMan: {
        time: 34,
        region: 'california',
        effects: ['crates'],
        actors: [
            { who: 'wagon', x: 40, y: 51 },
            { who: 'marlow', pose: 'stand', x: 92 },
            { who: 'table', x: 128, y: 56 },
            { who: 'mp', pose: 'sit', x: 138, y: 53, flip: true },
            { who: 'trooper', pose: 'stand', x: 176, y: 52, flip: true },
        ],
    },
    // Pickers and their crates along the orchard road
    orchard: {
        time: 28,
        region: 'california',
        view: 60,
        effects: ['crates'],
        actors: [
            { who: 'tree', x: 28, y: 50 },
            { who: 'tree', x: 96, y: 48 },
            { who: 'tree', x: 168, y: 50 },
            { who: 'marlow', pose: 'stand', x: 56 },
            { who: 'wanderer', pose: 'stand', x: 118, y: 54, flip: true },
            { who: 'barrels', x: 146, y: 57 },
            { who: 'follower', pose: 'walk', x: 186, y: 55, flip: true },
        ],
    },
    // A herd coming down the road at you
    cattleDrive: {
        time: 42,
        effects: ['dust'],
        weather: false,
        actors: [
            { who: 'marlow', pose: 'stand', x: 28 },
            { who: 'brahmin', pose: 'walk', x: 78, y: 56, flip: true, load: false, hide: 1 },
            { who: 'brahmin', pose: 'walk', x: 104, y: 49, flip: true, load: false, hide: 0 },
            { who: 'brahmin', pose: 'walk', x: 128, y: 54, flip: true, load: false, hide: 2 },
            { who: 'brahmin', pose: 'walk', x: 152, y: 47, flip: true, load: false, hide: 1 },
            { who: 'brahmin', pose: 'walk', x: 176, y: 52, flip: true, load: false, hide: 0 },
            { who: 'caravaneer', pose: 'walk', x: 194, y: 57, flip: true },
        ],
    },
    // Ghouls hauling salvage out of the water
    divers: {
        time: 46,
        region: 'california',
        view: 200,
        effects: ['pond'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 30 },
            { who: 'ghoul', pose: 'stand', x: 62, y: 55, flip: true },
            { who: 'ghoul', pose: 'walk', x: 150, y: 56, flip: true },
            { who: 'car', x: 176, y: 50 },
        ],
    },
    // A water train and the guns that guard it
    waterMerchants: {
        time: 48,
        actors: [
            { who: 'marlow', pose: 'stand', x: 36 },
            { who: 'caravaneer', pose: 'aim', x: 76, y: 55, flip: true },
            { who: 'barrels', x: 106, y: 57 },
            { who: 'brahmin', pose: 'stand', x: 150, y: 50, flip: true, load: 0, hide: 1 },
            { who: 'brahmin', pose: 'rest', x: 186, y: 54, flip: true, load: 0, hide: 2 },
        ],
    },
    // A man selling army crates off the roadside
    surplus: {
        time: 52,
        actors: [
            { who: 'rook', pose: 'stand', x: 50 },
            { who: 'marlow', pose: 'stand', x: 74 },
            { who: 'barrels', x: 124, y: 57 },
            { who: 'prospector', pose: 'stand', x: 158, y: 53, flip: true },
            { who: 'rock', x: 186, y: 54 },
        ],
    },
    // Someone hurrying to catch the wagon up
    catchUp: {
        time: 36,
        actors: [
            { who: 'follower', pose: 'run', x: 34 },
            { who: 'marlow', pose: 'stand', x: 86, flip: true },
            { who: 'wagon', pose: 'walk', x: 140, y: 51 },
        ],
    },
    // An officer met on the march
    officer: {
        time: 56,
        actors: [
            { who: 'marlow', pose: 'stand', x: 56 },
            { who: 'mp', pose: 'stand', x: 96, flip: true },
            { who: 'trooper', pose: 'walk', x: 140, y: 51 },
            { who: 'trooper', pose: 'walk', x: 162, y: 54 },
            { who: 'trooper', pose: 'walk', x: 184, y: 50 },
        ],
    },
    // A column of troopers on the march, and you passing it
    column: {
        time: 44,
        effects: ['dust'],
        weather: false,
        actors: [
            { who: 'wagon', pose: 'walk', x: 44, y: 46 },
            { who: 'trooper', pose: 'walk', x: 62, y: 56 },
            { who: 'trooper', pose: 'walk', x: 84, y: 54 },
            { who: 'trooper', pose: 'walk', x: 106, y: 56 },
            { who: 'trooper', pose: 'walk', x: 128, y: 54 },
            { who: 'trooper', pose: 'walk', x: 150, y: 56 },
            { who: 'mp', pose: 'walk', x: 180, y: 55 },
        ],
    },
    // The long climb to the pass
    grade: {
        time: 58,
        view: 310,
        effects: ['tilt'],
        actors: [
            { who: 'tom', pose: 'walk', x: 34 },
            { who: 'wagon', pose: 'walk', x: 88, y: 52 },
            { who: 'brahmin', pose: 'walk', x: 144, y: 50 },
            { who: 'marlow', pose: 'walk', x: 182, y: 53 },
        ],
    },
    // Everyone who missed the gate, camped outside it
    gateCamp: {
        time: 88,
        region: 'california',
        actors: [
            { who: 'wagon', pose: 'parked', x: 34, y: 48 },
            { who: 'marlow', pose: 'sit', x: 70, y: 55 },
            { who: 'fire', x: 94, y: 57 },
            { who: 'wanderer', pose: 'sit', x: 118, y: 55, flip: true },
            { who: 'dog', pose: 'stand', x: 138, y: 57, flip: true },
            { who: 'tent', x: 172, y: 49 },
            { who: 'caravaneer', pose: 'stand', x: 150, y: 50, flip: true },
        ],
    },
    // A roadhouse yard at the end of the day
    roadhouse: {
        time: 76,
        view: 140,
        actors: [
            { who: 'wagon', pose: 'parked', x: 36, y: 50 },
            { who: 'marlow', pose: 'stand', x: 88 },
            { who: 'house', x: 146, y: 50 },
            { who: 'caravaneer', pose: 'stand', x: 120, flip: true },
            { who: 'brahmin', pose: 'rest', x: 186, y: 57, flip: true },
        ],
    },
    // A Ranger's watch post
    rangerPost: {
        time: 46,
        actors: [
            { who: 'wagon', x: 38, y: 51 },
            { who: 'marlow', pose: 'stand', x: 90 },
            { who: 'trooper', pose: 'stand', x: 122, flip: true },
            { who: 'car', x: 172, y: 48 },
            { who: 'sandbags', x: 160, y: 57 },
        ],
    },
    // Two old ghouls walking home
    homecoming: {
        time: 68,
        region: 'california',
        actors: [
            { who: 'wagon', x: 40, y: 51 },
            { who: 'marlow', pose: 'stand', x: 92 },
            { who: 'ghoul', pose: 'walk', x: 140, y: 55 },
            { who: 'ghoul', pose: 'walk', x: 160, y: 53 },
        ],
    },
    // Ranch hands across the road, rifles out
    rustlers: {
        time: 60,
        actors: [
            { who: 'wagon', x: 36, y: 51 },
            { who: 'rook', pose: 'aim', x: 84 },
            { who: 'caravaneer', pose: 'aim', x: 128, y: 56, flip: true },
            { who: 'caravaneer', pose: 'stand', x: 150, y: 52, flip: true },
            { who: 'caravaneer', pose: 'aim', x: 172, y: 55, flip: true },
            { who: 'brahmin', pose: 'stand', x: 186, y: 47, flip: true, load: false },
        ],
    },
    // A speech from the back of a wagon, and the crowd it draws
    stump: {
        time: 40,
        region: 'california',
        actors: [
            { who: 'bunting', x: 150, y: 52 },
            { who: 'marlow', pose: 'stand', x: 30 },
            { who: 'prospector', pose: 'stand', x: 66, y: 55 },
            { who: 'trooper', pose: 'stand', x: 84, y: 52 },
            { who: 'wanderer', pose: 'stand', x: 102, y: 56 },
            { who: 'follower', pose: 'stand', x: 132, y: 54, flip: true },
            { who: 'wagon', x: 166, y: 50, flip: true },
        ],
    },
    // Two outfits side by side on the open road
    race: {
        time: 38,
        effects: ['dust'],
        weather: false,
        actors: [
            { who: 'rivalWagon', pose: 'walk', x: 96, y: 46 },
            { who: 'brahmin', pose: 'walk', x: 152, y: 46, hide: 2 },
            { who: 'caravaneer', pose: 'run', x: 186, y: 47 },
            { who: 'wagon', pose: 'walk', x: 60, y: 57 },
            { who: 'brahmin', pose: 'walk', x: 116, y: 57, hide: 0 },
            { who: 'marlow', pose: 'walk', x: 150, y: 58 },
        ],
    },
    // A homestead gone dry
    homestead: {
        time: 54,
        view: 80,
        actors: [
            { who: 'house', x: 150, y: 49 },
            { who: 'windmill', x: 196, y: 50 },
            { who: 'well', x: 96, y: 52 },
            { who: 'marlow', pose: 'stand', x: 36 },
            { who: 'tom', pose: 'stand', x: 58, y: 54 },
            { who: 'prospector', pose: 'stand', x: 124, flip: true },
            { who: 'dog', pose: 'stand', x: 146, y: 57, flip: true },
        ],
    },
    // The caravan strung out along the edge of the dry lake
    dryLake: {
        time: 52,
        region: 'highway',
        view: 260,
        effects: ['heat'],
        actors: [
            { who: 'tom', pose: 'walk', x: 22, y: 54 },
            { who: 'wagon', pose: 'walk', x: 72, y: 52 },
            { who: 'brahmin', pose: 'walk', x: 126, y: 52 },
            { who: 'marlow', pose: 'walk', x: 164 },
            { who: 'juno', pose: 'walk', x: 190, y: 53 },
        ],
    },
    // Late at camp: one of you up by the wagon with the radio, the fire burning low
    radio: {
        time: 94,
        actors: [
            { who: 'fire', x: 40, y: 55 },
            { who: 'marlow', pose: 'stand', x: 96, y: 55 },
            { who: 'juno', pose: 'sit', x: 118, y: 56, flip: true },
            { who: 'wagon', pose: 'parked', x: 156, y: 50 },
        ],
    },

    // ---- What the road remembers ----
    // A ghoul's salvage cart pulled alongside
    salvageCart: {
        time: 62,
        effects: ['crates'],
        actors: [
            { who: 'wagon', x: 36, y: 50 },
            { who: 'marlow', pose: 'stand', x: 84 },
            { who: 'ghoul', pose: 'stand', x: 104, y: 57, flip: true },
            { who: 'brahmin', pose: 'stand', x: 170, y: 50, flip: true, load: 4 },
        ],
    },
    // A man on foot, running to catch you
    foreman: {
        time: 44,
        actors: [
            { who: 'caravaneer', pose: 'run', x: 36 },
            { who: 'marlow', pose: 'stand', x: 90, flip: true },
            { who: 'brahmin', pose: 'stand', x: 132, y: 51 },
            { who: 'wagon', x: 172, y: 49 },
        ],
    },
    // Legion scouts on both sides of the road
    ambush: {
        time: 70,
        region: 'mojave',
        actors: [
            { who: 'legionary', pose: 'aim', x: 24, y: 55 },
            { who: 'marlow', pose: 'stand', x: 70 },
            { who: 'wagon', x: 112, y: 49 },
            { who: 'vulpes', pose: 'stand', x: 150, y: 56, flip: true },
            { who: 'legionary', pose: 'aim', x: 182, y: 52, flip: true },
        ],
    },

    // ---- A second thing to find at each sight ----
    // Ghouls keeping the old water running
    watershed: {
        time: 48,
        effects: ['pond'],
        actors: [
            { who: 'marlow', pose: 'stand', x: 32 },
            { who: 'juno', pose: 'stand', x: 52, y: 54 },
            { who: 'ghoul', pose: 'stand', x: 150, y: 56, flip: true },
            { who: 'ghoul', pose: 'stand', x: 174, y: 50, flip: true },
        ],
    },
    // Camped indoors, everyone facing the same way
    pictureHouse: {
        time: 90,
        actors: [
            { who: 'fire', x: 30, y: 56 },
            { who: 'tom', pose: 'stand', x: 58, y: 52 },
            { who: 'marlow', pose: 'sit', x: 84, y: 55 },
            { who: 'juno', pose: 'sit', x: 104, y: 56 },
            { who: 'ines', pose: 'sit', x: 124, y: 54 },
            { who: 'screen', x: 166, y: 52 },
        ],
    },
    // A roadside stand in the heat
    jerkyStand: {
        time: 50,
        effects: ['heat'],
        actors: [
            { who: 'ines', pose: 'stand', x: 44 },
            { who: 'marlow', pose: 'stand', x: 72 },
            { who: 'shack', x: 144, y: 51 },
            { who: 'wanderer', pose: 'stand', x: 108, y: 54, flip: true },
        ],
    },
    // Your fire, and another one far out on the salt
    saltCamp: {
        time: 92,
        view: 260,
        actors: [
            { who: 'wagon', pose: 'parked', x: 34, y: 49 },
            { who: 'marlow', pose: 'stand', x: 78 },
            { who: 'fire', x: 100, y: 57 },
            { who: 'fire', x: 168, y: 45 },
            { who: 'wanderer', pose: 'stand', x: 180, y: 44, flip: true },
        ],
    },
    // The man in the general store, with the town still burning
    generalStore: {
        time: 62,
        effects: ['smoke'],
        smokeX: 30,
        smokeY: 34,
        actors: [
            { who: 'house', x: 150, y: 50 },
            { who: 'marlow', pose: 'stand', x: 62 },
            { who: 'powderGanger', pose: 'stand', x: 104, y: 55, flip: true },
            { who: 'barrels', x: 190, y: 56 },
        ],
    },
    // A trooper who never left his post
    lastTrooper: {
        time: 84,
        effects: ['glow'],
        glowX: 170,
        actors: [
            { who: 'marlow', pose: 'stand', x: 50 },
            { who: 'house', x: 142, y: 50 },
            { who: 'trooper', pose: 'aim', x: 136, y: 51, flip: true },
        ],
    },
    // A small army camp, upwind
    armyCamp: {
        time: 80,
        actors: [
            { who: 'marlow', pose: 'stand', x: 46 },
            { who: 'fire', x: 92, y: 57 },
            { who: 'mp', pose: 'sit', x: 116, y: 55, flip: true },
            { who: 'tent', x: 152, y: 49 },
            { who: 'trooper', pose: 'stand', x: 138, y: 52, flip: true },
            { who: 'sandbags', x: 182, y: 57 },
        ],
    },
    // The cook and the cookfire
    cook: {
        time: 46,
        actors: [
            { who: 'tom', pose: 'stand', x: 36 },
            { who: 'marlow', pose: 'stand', x: 60 },
            { who: 'fire', x: 88, y: 57 },
            { who: 'wanderer', pose: 'stand', x: 108, y: 53, flip: true },
            { who: 'table', x: 140, y: 55 },
            { who: 'shack', x: 176, y: 48 },
        ],
    },
    // The quarry crew at cards in the evening
    messHall: {
        time: 80,
        actors: [
            { who: 'shack', x: 40, y: 47 },
            { who: 'marlow', pose: 'sit', x: 84, y: 55 },
            { who: 'table', x: 112, y: 57 },
            { who: 'prospector', pose: 'sit', x: 138, y: 55, flip: true },
            { who: 'caravaneer', pose: 'sit', x: 118, y: 51, flip: true },
            { who: 'wanderer', pose: 'stand', x: 170, y: 53, flip: true },
            { who: 'barrels', x: 192, y: 56 },
        ],
    },

    // ---- Between the crew: 'subject' is whose scene it is, 'partner' the other hand ----
    // One comes back at a run; the other is waiting with the wagon
    report: {
        time: 72,
        actors: [
            { who: 'wagon', x: 44, y: 51 },
            { who: 'partner', pose: 'stand', x: 96 },
            { who: 'subject', pose: 'walk', x: 150, flip: true },
        ],
    },
    // The two of them at the fire, you off to one side
    twoAtFire: {
        time: 90,
        actors: [
            { who: 'marlow', pose: 'stand', x: 28 },
            { who: 'subject', pose: 'sit', x: 86, y: 55 },
            { who: 'fire', x: 110, y: 57 },
            { who: 'partner', pose: 'sit', x: 136, y: 55, flip: true },
            { who: 'wagon', pose: 'parked', x: 176, y: 48 },
        ],
    },
    // The two of them on watch, the camp asleep behind them
    nightWatch: {
        time: 96,
        actors: [
            { who: 'wagon', pose: 'parked', x: 36, y: 48 },
            { who: 'fire', x: 74, y: 52 },
            { who: 'brahmin', pose: 'rest', x: 104, y: 50 },
            { who: 'subject', pose: 'stand', x: 144, y: 56 },
            { who: 'partner', pose: 'stand', x: 168, y: 56, flip: true },
        ],
    },
    // The two of them walking together beside the wagon
    walkingTalk: {
        time: 36,
        actors: [
            { who: 'wagon', pose: 'walk', x: 46, y: 50 },
            { who: 'brahmin', pose: 'walk', x: 102, y: 50 },
            { who: 'partner', pose: 'walk', x: 140, y: 56 },
            { who: 'subject', pose: 'walk', x: 160, y: 55 },
        ],
    },
    // A brahmin that has picked its favorite
    favorite: {
        time: 32,
        actors: [
            { who: 'partner', pose: 'stand', x: 36 },
            { who: 'wagon', x: 84, y: 49 },
            { who: 'brahmin', pose: 'walk', x: 132, y: 55, load: false, hide: 0 },
            { who: 'subject', pose: 'walk', x: 172, y: 55 },
        ],
    },
    // A rockfall across the road, and two opinions about it
    rockfall: {
        time: 42,
        actors: [
            { who: 'wagon', x: 34, y: 51 },
            { who: 'partner', pose: 'stand', x: 84, y: 53 },
            { who: 'subject', pose: 'stand', x: 108 },
            { who: 'boulder', x: 146, y: 50 },
            { who: 'boulder', x: 168, y: 56, flip: true },
            { who: 'rock', x: 142, y: 57 },
            { who: 'boulder', x: 190, y: 51 },
        ],
    },
};
