/*
 * FIGHTS
 *
 * When an event outcome has a line like "fight: vipers", the caravan stops and
 * the attackers come at you. Tap them to shoot. Each tap spends ammo, and when
 * the ammo runs out (or you tap "Run for it") you lose the fight.
 *
 * GROUPS are who can attack. The name after "fight:" in events.txt must match
 * one of the names on the left here (raiders, vipers, and so on).
 *   title:      shown at the top of the screen during the fight
 *   attackers:  who comes at you, in order (from ENEMIES below)
 *   atOnce:     how many can be attacking at the same time
 *   won / lost: what the player reads afterwards, and what changes. Changes
 *               use the same names as "effects:" in events.txt.
 *
 * ENEMIES are the kinds of attacker.
 *   art:     which picture (people: raider 0, viper 1, jackal 2, fiend 3,
 *            powder ganger 4, super mutant 5, feral ghoul 6, Great Khan 7,
 *            Legionary 8; creatures:
 *            gecko 0, mole rat 1, bighorner 2, radscorpion 3, cazador 4)
 *   sheet:   'enemies' for people and mutants, 'creatures' for animals
 *   moves:   'cover' pops up from behind rocks to shoot;
 *            'charge' runs at the caravan; 'fly' charges in a wobbly line
 *   hits:    shots it takes to bring down
 *   aim:     seconds between popping up and firing (lower is deadlier)
 *   speed:   how fast chargers run, in pixels per second
 *   damage:  health a crew member loses when it hits them
 *   wagon:   wagon damage when it hits (dynamite!)
 */

export const groups = {
    raiders: {
        title: 'Raiders',
        attackers: ['raider', 'raider', 'raider', 'raider', 'raider'],
        atOnce: 2,
        won: { text: 'The last raider drops. You pick through what they left behind.', effects: { caps: 25, ammo: 15 } },
        lost: { text: 'The raiders swarm the wagon and make off with what they can carry.', effects: { caps: -60, food: -30 } },
    },
    vipers: {
        title: 'Viper Gang',
        attackers: ['viper', 'viper', 'viper', 'viper', 'viper', 'viper'],
        atOnce: 3,
        won: { text: 'The Vipers break and run for the hills. One of them dropped a bag of caps.', effects: { caps: 30, ammo: 10 } },
        lost: { text: 'The Vipers loot the wagon and vanish into the rocks, laughing.', effects: { caps: -50, food: -20, water: -10 } },
    },
    jackals: {
        title: 'Jackal Gang',
        attackers: ['jackal', 'jackal', 'jackal', 'jackal', 'jackal'],
        atOnce: 2,
        won: { text: 'The Jackals scatter. They weren\'t carrying much, but it\'s something.', effects: { caps: 15, ammo: 10 } },
        lost: { text: 'The Jackals grab what they can and run.', effects: { food: -25, water: -15 } },
    },
    fiends: {
        title: 'Fiends',
        attackers: ['fiend', 'fiend', 'fiend', 'fiend', 'fiend'],
        atOnce: 2,
        won: { text: 'The Fiends are dead or gone. They left chems and caps in the dirt.', effects: { caps: 30, stimpaks: 1 } },
        lost: { text: 'The Fiends tear through the cargo looking for chems.', effects: { caps: -40, stimpaks: -1, food: -20 } },
    },
    powderGangers: {
        title: 'Powder Gangers',
        attackers: ['powderGanger', 'powderGanger', 'powderGanger', 'powderGanger'],
        atOnce: 2,
        won: { text: 'The Powder Gangers pull back, out of dynamite and out of nerve.', effects: { caps: 20, parts: 1 } },
        lost: { text: 'A last stick of dynamite sends everyone diving. When the smoke clears, they\'ve taken what they wanted.', effects: { caps: -50, wagon: -10 } },
    },
    mutants: {
        title: 'Super Mutants',
        attackers: ['superMutant', 'superMutant', 'superMutant'],
        atOnce: 2,
        won: { text: 'The last mutant falls with a crash you feel through your boots.', effects: { ammo: 20 } },
        lost: { text: 'The mutants smash a wheel and take a brahmin, bellowing about "puny humans."', effects: { brahmin: -1, wagon: -15 } },
    },
    ghouls: {
        title: 'Feral Ghouls',
        attackers: ['ghoul', 'ghoul', 'ghoul', 'ghoul', 'ghoul', 'ghoul', 'ghoul'],
        atOnce: 3,
        won: { text: 'The ferals lie still. Nobody wants to look too closely.', effects: {} },
        lost: { text: 'You get the wagon moving and outrun them, barely.', effects: { food: -15, rads: 30 } },
    },
    khans: {
        title: 'Great Khans',
        attackers: ['khan', 'khan', 'khan', 'khan', 'khan'],
        atOnce: 2,
        won: { text: 'The Khans ride off cursing, leaving a saddlebag of chems and caps behind.', effects: { caps: 30, stimpaks: 1 } },
        lost: { text: 'The Khans ride circles around the wagon and help themselves.', effects: { caps: -50, food: -20, ammo: -10 } },
    },
    legion: {
        title: "Caesar's Legion",
        attackers: ['legionary', 'legionary', 'legionary', 'legionary'],
        atOnce: 2,
        won: { text: 'The last legionary falls without a sound. His machete is still better steel than yours.', effects: { ammo: 15, parts: 1 } },
        lost: { text: 'The Legion drives you off the road. You leave a brahmin behind and don\'t look back.', effects: { brahmin: -1, food: -20 } },
    },
    radscorpions: {
        title: 'Radscorpions',
        attackers: ['radscorpion', 'radscorpion', 'radscorpion'],
        atOnce: 2,
        won: { text: 'The radscorpions are dead. There\'s good meat under all that shell.', effects: { food: 30 } },
        lost: { text: 'You leave the radscorpions behind, and a few supplies with them.', effects: { food: -20, water: -10 } },
    },
    cazadors: {
        title: 'Cazadors',
        attackers: ['cazador', 'cazador', 'cazador', 'cazador'],
        atOnce: 2,
        won: { text: 'The buzzing stops. Everyone checks each other for stings.', effects: {} },
        lost: { text: 'You run, swatting and shouting, and leave supplies scattered behind you.', effects: { food: -20, water: -15 } },
    },
};

export const enemies = {
    raider: { art: 0, sheet: 'enemies', moves: 'cover', hits: 1, aim: 2.2, damage: 10 },
    viper: { art: 1, sheet: 'enemies', moves: 'cover', hits: 1, aim: 1.9, damage: 10 },
    jackal: { art: 2, sheet: 'enemies', moves: 'cover', hits: 1, aim: 2.4, damage: 8 },
    fiend: { art: 3, sheet: 'enemies', moves: 'cover', hits: 2, aim: 1.8, damage: 12 },
    powderGanger: { art: 4, sheet: 'enemies', moves: 'cover', hits: 1, aim: 2.6, damage: 12, wagon: 4 },
    superMutant: { art: 5, sheet: 'enemies', moves: 'cover', hits: 4, aim: 2.4, damage: 18 },
    ghoul: { art: 6, sheet: 'enemies', moves: 'charge', hits: 1, speed: 42, damage: 8 },
    khan: { art: 7, sheet: 'enemies', moves: 'cover', hits: 1, aim: 2.0, damage: 11 },
    legionary: { art: 8, sheet: 'enemies', moves: 'cover', hits: 2, aim: 1.9, damage: 12 },
    radscorpion: { art: 3, sheet: 'creatures', moves: 'charge', hits: 3, speed: 24, damage: 14 },
    cazador: { art: 4, sheet: 'creatures', moves: 'fly', hits: 1, speed: 55, damage: 12 },
};

// Rounds of ammo each tap uses
export const ammoPerShot = 1;

// S.P.E.C.I.A.L. in a fight (and on a hunt), using the crew's best at each:
// each point of Perception above average makes targets this many pixels easier to hit,
export const perceptionReach = 1;
// each point of Agility above average gives you this many more seconds before someone fires,
export const agilityAim = 0.12;
// and each point of Luck is this percent chance of a shot counting double.
export const luckDouble = 3;

// Words on the fight screen
export const ammoLabel = 'Ammo';
export const leftLabel = 'Left';
export const runLabel = 'Run for it';
export const startText = 'Tap them to shoot!';
export const wonHeading = 'Victory';
export const lostHeading = 'Overrun';
export const outOfAmmo = 'Out of ammo!';
export const ranText = 'You whip the brahmin into a run and leave the fight behind.';
