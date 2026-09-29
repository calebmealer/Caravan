// Crew members: health, conditions, S.P.E.C.I.A.L. bonuses, and deaths.

import * as rules from '../data/rules.js';
import * as crewData from '../data/crew.js';
import * as text from '../data/text.js';
import { clamp, rand, roll, withName } from './util.js';

// The crew on this journey: you, then the hands you hired. It's filled from the roster by
// setCrew() at the start of a journey or when one is loaded, and keeps the same order as
// state.crew. Each member's `art` is their place in the roster, which is where their
// sprites and portraits are.
export const members = [];
export const count = 1 + crewData.hireCount;
export const rosterSize = crewData.roster.length;

export function setCrew(names) {
    const picked = names.map((name) => crewData.roster.findIndex((person) => person.name === name));
    const valid = picked.length === count && picked.every((index) => index >= 0) && picked[0] === 0;
    const indexes = valid ? picked : crewData.defaultCrew.map((name) => crewData.roster.findIndex((person) => person.name === name));
    members.length = 0;
    for (const index of indexes) members.push({ ...crewData.roster[index], art: index });
    return members.map((member) => member.name);
}

setCrew(crewData.defaultCrew);

// Which portrait to show for someone in the crew (greyed out once they've died)
export const portraitFrame = (state, index) => members[index].art + (state.crew[index].alive ? 0 : rosterSize);

export const STRENGTH = 0;
export const PERCEPTION = 1;
export const ENDURANCE = 2;
export const CHARISMA = 3;
export const INTELLIGENCE = 4;
export const AGILITY = 5;
export const LUCK = 6;

export function newMember() {
    return {
        alive: true,
        justDied: false,        // not yet announced to the player
        health: rules.maxHealth,
        rads: 0,
        injured: false,
        sick: false,
        dehydrated: false,
        addicted: false,
        radWarned: false,       // already told the player about rad sickness
        cause: 'exhaustion',
    };
}

export function living(state) {
    return state.crew.filter((member) => member.alive).length;
}

export function averageHealth(state) {
    const alive = state.crew.filter((member) => member.alive);
    return alive.length ? Math.floor(alive.reduce((total, member) => total + member.health, 0) / alive.length) : 0;
}

export function healthLevel(health) {
    if (health >= rules.healthGood) return 0;
    if (health >= rules.healthFair) return 1;
    if (health >= rules.healthPoor) return 2;
    return 3;
}

export const healthWord = (health) => text.healthWords[healthLevel(health)];

// Who in the living crew has the highest of a stat (hired hands win ties)
export function bestAt(state, stat) {
    let best = -1;

    for (let index = count - 1; index >= 0; --index) {
        if (state.crew[index].alive && (best < 0 || members[index].special[stat] > members[best].special[stat])) {
            best = index;
        }
    }

    return Math.max(best, 0);
}

export function stimpakHeal(state) {
    const intelligence = members[bestAt(state, INTELLIGENCE)].special[INTELLIGENCE];
    return Math.max(rules.stimpakHeal + (intelligence - rules.specialAverage) * rules.intelligenceHealBonus, 1);
}

// A store price after your Charisma discount
export function barterPrice(price) {
    const charisma = members[0].special[CHARISMA];
    const percent = 100 - (charisma - rules.specialAverage) * rules.charismaDiscount;
    return Math.max(Math.floor((price * percent + 50) / 100), 1);
}

// What selling something is worth; never more than buying it back
export function barterSellPrice(price) {
    const charisma = members[0].special[CHARISMA];
    const percent = rules.sellPercent + (charisma - rules.specialAverage) * rules.charismaDiscount;
    const value = Math.floor((price * percent + 50) / 100);
    return Math.max(Math.min(value, barterPrice(price) - 1), 1);
}

// A random living crew member, preferring the hired hands over you
export function pickVictim(state) {
    const hands = [];

    for (let index = 1; index < count; ++index) {
        if (state.crew[index].alive) hands.push(index);
    }

    return hands.length ? hands[rand(hands.length)] : 0;
}

export function changeHealth(member, amount, cause) {
    if (!member.alive) return;

    member.health = clamp(member.health + amount, 0, rules.maxHealth);

    if (member.health === 0) {
        member.alive = false;
        member.justDied = true;
        member.cause = cause;
    }
}

// `index` is their place in the crew, for anyone who takes less radiation (a ghoul)
export function addRads(member, amount, index = -1) {
    if (!member.alive) return;

    const resist = amount > 0 && index >= 0 ? members[index].radResist || 0 : 0;
    member.rads = Math.max(member.rads + Math.round(amount * (1 - resist)), 0);

    if (member.rads >= rules.radsFatal) {
        changeHealth(member, -member.health, 'radiation');
    }
}

function radsCost(rads) {
    if (rads >= rules.radsCritical) return rules.radsCriticalCost;
    if (rads >= rules.radsSevere) return rules.radsSevereCost;
    if (rads >= rules.radsMild) return rules.radsMildCost;
    return 0;
}

// Condition names, worst first, for crew cards and the crew screen
export function conditions(member) {
    const names = crewData.conditionNames;
    const list = [];
    if (member.sick) list.push(names.sick);
    if (member.dehydrated) list.push(names.dehydrated);
    if (member.rads >= rules.radsMild) list.push(names.radSick);
    if (member.injured) list.push(names.injured);
    if (member.addicted) list.push(names.addicted);
    return list;
}

// One day of health changes for everyone. Returns a message worth showing
// (someone falling sick, say) and its banner icon, or an empty message.
export function dailyHealth(state, resting, starving, parched) {
    const pace = rules.paces[state.pace];
    const ration = rules.rations[state.rations];
    let message = '';
    let icon = null;

    state.crew.forEach((member, index) => {
        if (!member.alive) return;

        // Add up the day's costs, remembering the biggest as the likely cause of death
        let total = 0;
        let biggest = 0;
        let cause = 'exhaustion';
        const add = (amount, why) => {
            total += amount;

            if (amount > biggest) {
                biggest = amount;
                cause = why;
            }
        };

        const recovery = resting ? rules.restRecovery : rules.dailyRecovery;
        add(ration.healthCost + (resting ? 0 : pace.healthCost), 'exhaustion');

        if (starving) add(rules.starvingCost, 'starvation');

        member.dehydrated = parched;

        if (parched) add(rules.dehydrationCost, 'thirst');

        if (member.injured) {
            add(rules.injuryCost, 'wounds');
            member.injured = !roll(resting ? rules.injuryRecoverResting : rules.injuryRecover);
        }

        if (member.sick) {
            add(rules.sicknessCost, 'sickness');
            member.sick = !roll(resting ? rules.sicknessRecoverResting : rules.sicknessRecover);
        } else {
            const endurance = members[index].special[ENDURANCE];
            let chance = rules.sicknessChance - (endurance - rules.specialAverage) * rules.enduranceSicknessBonus;

            if (state.rations === rules.rations.length - 1) chance += rules.sicknessChanceBareBones;
            if (!resting && state.pace === rules.paces.length - 1) chance += rules.sicknessChanceGrueling;
            if (parched) chance += rules.sicknessChanceDehydrated;

            if (rand(1000) < chance) {
                member.sick = true;

                if (!message) {
                    message = withName(crewData.fellSick, members[index].name);
                    icon = 'skull';
                }
            }
        }

        if (member.addicted) {
            add(rules.addictionCost, 'withdrawal');
            member.addicted = !roll(resting ? rules.addictionRecoverResting : rules.addictionRecover);
        }

        add(radsCost(member.rads), 'radiation');

        if (member.rads >= rules.radsMild && !member.radWarned) {
            member.radWarned = true;

            if (!message) {
                message = withName(crewData.gotRadSick, members[index].name);
                icon = 'radiation';
            }
        }

        changeHealth(member, recovery - total, cause);
    });

    return { message, icon };
}

// The pages announcing deaths since the last call, as { index, text } (your own is left to the ending)
export function takeDeaths(state) {
    const pages = [];

    state.crew.forEach((member, index) => {
        if (!member.justDied) return;

        member.justDied = false;

        if (index === 0) return;

        const name = members[index].name;
        pages.push({
            index,
            text: withName(crewData.deaths[member.cause] || crewData.deaths.exhaustion, name) + '\n\n' +
                withName(crewData.burials[rand(crewData.burials.length)], name),
        });
    });

    return pages;
}
