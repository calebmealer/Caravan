/*
 * HUNTING
 *
 * "Hunt" on the trail menu spends a day stopped by the road. Animals cross the
 * scene; tap them to shoot. Each tap uses ammo. When time runs out, the crew
 * hauls back what they can carry. Dangerous animals charge the caravan and
 * hurt someone if they get there.
 *
 * ANIMALS:
 *   name:       shown when you bag one
 *   art:        which creature picture (gecko 0, mole rat 1, bighorner 2,
 *               radscorpion 3, cazador 4)
 *   where:      anywhere, california, or mojave
 *   chance:     how often it shows up compared to the others
 *   meat:       pounds of food it's worth
 *   hits:       shots it takes to bring down
 *   speed:      pixels per second
 *   dangerous:  true if it charges the caravan instead of running past
 *   damage:     health lost by whoever it reaches (dangerous animals only)
 */

export const animals = [
    { name: 'Gecko', art: 0, where: 'anywhere', chance: 5, meat: 8, hits: 1, speed: 75 },
    { name: 'Mole rat', art: 1, where: 'anywhere', chance: 4, meat: 12, hits: 1, speed: 48 },
    { name: 'Bighorner', art: 2, where: 'mojave', chance: 2, meat: 45, hits: 3, speed: 32 },
    { name: 'Radscorpion', art: 3, where: 'anywhere', chance: 1, meat: 25, hits: 3, speed: 26, dangerous: true, damage: 15 },
    { name: 'Cazador', art: 4, where: 'mojave', chance: 1, meat: 4, hits: 1, speed: 60, dangerous: true, damage: 12 },
];

// How long a hunt lasts, in seconds
export const huntSeconds = 25;

// The most food the crew can carry back from one hunt, in pounds
export const carryLimit = 100;

// Most animals on screen at once
export const atOnce = 3;

// Seconds between new animals appearing (a random time between these)
export const spawnMin = 0.8;
export const spawnMax = 2.2;

// Words on the hunting screen
export const menuLabel = 'Hunt for food';
export const heading = 'Hunting';
export const startText = 'Tap the animals to shoot!';
export const timeLabel = 'Time';
export const ammoLabel = 'Ammo';
export const meatLabel = 'Meat';
export const noAmmo = 'You need ammo to hunt.';
export const outOfAmmo = 'Out of ammo!';
export const bagged = 'Bagged: {list}.';
export const nothing = 'You come back empty-handed.';
export const broughtBack = 'You bring back {n} pounds of meat.';
export const tooMuch = 'You shot {total} pounds of meat, but the crew can only carry {n} pounds back to the wagon.';
export const hurtBy = '{name} was hurt by a {animal}.';
