// Random events: reading events.txt, picking an event that fits, and playing it out.
//
// The events themselves are written in events.txt; the format is explained at
// the top of that file. If the file has a mistake, the game shows which line to fix.

import * as rules from '../data/rules.js';
import * as text from '../data/text.js';
import { landmarks } from '../data/trail.js';
import * as crew from './crew.js';
import * as crewData from '../data/crew.js';
import { advanceDay, cargoCapacity, cargoUsed, checkStatus, fixWagon } from './caravan.js';
import { clamp, fill, rand, withName } from './util.js';
import { groups as fightGroups } from '../data/fights.js';
import { pictures } from '../data/pictures.js';

// ---- Reading events.txt -------------------------------------------------------

const STATS = {
    caps: 'caps', food: 'food', water: 'water', ammo: 'ammo', stimpaks: 'stimpaks', stimpak: 'stimpaks',
    radaway: 'radaway', brahmin: 'brahmin', parts: 'parts', 'spare parts': 'parts', wagon: 'wagon',
    health: 'health', days: 'days', day: 'days', miles: 'miles', mile: 'miles', hurt: 'hurt', rads: 'rads',
    rad: 'rads', injured: 'injured', sick: 'sick', addicted: 'addicted',
};

const SPECIAL = {
    strength: 'STR', perception: 'PER', endurance: 'END', charisma: 'CHA', intelligence: 'INT', agility: 'AGI',
    luck: 'LCK',
};

const SPECIAL_INDEX = {
    strength: crew.STRENGTH, perception: crew.PERCEPTION, endurance: crew.ENDURANCE, charisma: crew.CHARISMA,
    intelligence: crew.INTELLIGENCE, agility: crew.AGILITY, luck: crew.LUCK,
};

for (const [name, tag] of Object.entries(SPECIAL)) {
    STATS[name] = name;
    STATS[tag.toLowerCase()] = name;
}

STATS.luk = 'luck';

const CONDITIONS = new Set(['injured', 'sick', 'addicted']);
const NOT_NEEDABLE = new Set(['health', 'days', 'miles', 'hurt', 'rads', 'injured', 'sick', 'addicted']);
const WHERE = { anywhere: [0, 100000], california: [0, 299], mojave: [300, 100000] };

// The kinds of weather an event can wait for ("clear" is a day with none)
const WEATHERS = ['rain', 'dust', 'radstorm', 'heat', 'clear'];
const REPLACEMENTS = { '‘': "'", '’': "'", '“': '"', '”': '"', '–': '-', '—': ' - ', '…': '...', ' ': ' ' };
const MAX_CHOICES = 4;
const MAX_TITLE = 32;
const MAX_LABEL = 34;

export class EventsError extends Error {}

function fail(line, message) {
    throw new EventsError(`events.txt line ${line}: ${message}`);
}

function addText(existing, newText, newParagraph) {
    if (!existing) return newText;
    return existing + (newParagraph ? '\n\n' : ' ') + newText;
}

function parseAmounts(value, line, signed) {
    const amounts = [];

    for (let part of value.split(',')) {
        part = part.trim();

        if (!part) continue;

        if (signed && STATS[part.toLowerCase()] && CONDITIONS.has(STATS[part.toLowerCase()])) {
            amounts.push({ stat: STATS[part.toLowerCase()], value: 1 });
            continue;
        }

        const match = part.match(/^([a-zA-Z ]+?)\s*([+-]?\d+)$/);

        if (!match) {
            fail(line, `I couldn't read "${part}". Write it like ${signed ? '"ammo -20"' : '"ammo 20"'}.`);
        }

        const name = match[1].trim().toLowerCase();
        const number = match[2];

        if (!Object.prototype.hasOwnProperty.call(STATS, name)) {
            fail(line, `"${name}" isn't something the caravan has. Use one of: ` +
                [...new Set(Object.values(STATS))].sort().join(', ') + '.');
        }

        const stat = STATS[name];

        if (CONDITIONS.has(stat)) fail(line, `Write "${name}" on its own, without a number.`);
        if (signed && SPECIAL[stat]) fail(line, `"${name}" can only be used in "needs:", not in "effects:".`);
        if (!signed && SPECIAL[stat] && !(parseInt(number) >= 1 && parseInt(number) <= 10)) {
            fail(line, 'S.P.E.C.I.A.L. stats go from 1 to 10.');
        }

        if (signed && stat === 'days') {
            if (number[0] === '-' || parseInt(number) <= 0) fail(line, 'Write days as a plain number of days lost, like "days 2".');
        } else if (signed) {
            if (number[0] !== '+' && number[0] !== '-') {
                fail(line, `Put + or - before the number in "${part}", like "${name} -${number}" or "${name} +${number}".`);
            }
        } else {
            if (NOT_NEEDABLE.has(stat)) fail(line, `"${name}" can't be used in "needs:".`);
            if (number[0] === '+' || number[0] === '-' || parseInt(number) <= 0) {
                fail(line, `Write needs as a plain number above zero, like "${name} 20".`);
            }
        }

        amounts.push({ stat, value: parseInt(number) });
    }

    if (!amounts.length) fail(line, 'This line is empty after the colon.');
    return amounts;
}

function parseFlags(value, line) {
    const flags = value.split(',').map((part) => part.trim().toLowerCase().replace(/ /g, '_')).filter(Boolean);

    for (const flag of flags) {
        if (!/^[a-z0-9_-]+$/.test(flag)) fail(line, 'Memory names can only use letters, numbers, and underscores, like "helped_ncr".');
    }

    if (!flags.length) fail(line, 'This line is empty after the colon.');
    return flags;
}

export function parseEvents(source) {
    const events = [];
    let event = null;
    let newParagraph = false;
    const lines = source.split(/\r?\n/);

    lines.forEach((rawLine, index) => {
        const lineNumber = index + 1;

        for (const [bad, good] of Object.entries(REPLACEMENTS)) rawLine = rawLine.split(bad).join(good);

        const line = rawLine.trim();

        if (line.startsWith('#')) return;

        if (!line) {
            newParagraph = true;
            return;
        }

        const paragraphBreak = newParagraph;
        newParagraph = false;

        if (line.startsWith('===')) {
            const title = line.replace(/^=+/, '').trim();

            if (!title) fail(lineNumber, 'The event needs a title after "===".');
            if (title.length > MAX_TITLE) fail(lineNumber, `The title "${title}" is too long. Keep it under ${MAX_TITLE} characters.`);

            event = {
                title, line: lineNumber, minMile: 0, maxMile: 100000, weight: 1, once: false, wild: false, picture: 'road', weather: [],
                needs: [], after: [], unless: [], scene: '', choices: [], sight: null, stay: null, crew: null, with: [],
            };
            events.push(event);
            return;
        }

        if (!event) fail(lineNumber, 'Start each event with a title line, like "=== Raiders!".');

        const started = Boolean(event.scene || event.choices.length);
        const choice = event.choices[event.choices.length - 1];
        const outcome = choice && choice.outcomes[choice.outcomes.length - 1];
        const key = line.match(/^(where|weight|needs|once|effects|sets|after|unless|wild|fight|picture|weather|explore|camp|crew|with)\s*:\s*(.*)$/i);

        if (key) {
            const name = key[1].toLowerCase();
            const value = key[2].trim();

            if (['where', 'weight', 'once', 'after', 'unless', 'wild', 'picture', 'weather', 'explore', 'camp', 'crew', 'with'].includes(name) && started) {
                fail(lineNumber, `"${name}:" must go right under the event title, before the scene.`);
            }

            if (name === 'where') {
                const lowered = value.toLowerCase();

                if (WHERE[lowered]) {
                    [event.minMile, event.maxMile] = WHERE[lowered];
                } else {
                    const miles = lowered.match(/^miles?\s+(\d+)\s*-\s*(\d+)$/);

                    if (!miles) fail(lineNumber, 'Write "where:" as anywhere, california, mojave, or a range like "miles 170-300".');

                    event.minMile = parseInt(miles[1]);
                    event.maxMile = parseInt(miles[2]);

                    if (event.minMile > event.maxMile) fail(lineNumber, 'The first mile number should be the smaller one.');
                }
            } else if (name === 'explore' || name === 'camp') {
                // Tied to a sight: happens when the crew stops there and looks around, or
                // makes camp there; never at random on the road
                const index = landmarks.findIndex((place) => place.name.toLowerCase() === value.toLowerCase());
                const sights = landmarks.filter((place, at) => at > 0 && at < landmarks.length - 1 && !place.town).map((place) => place.name);

                if (event.sight) fail(lineNumber, 'An event can only have one "explore:" or "camp:" line.');
                if (index < 0 || !sights.includes(landmarks[index].name)) {
                    fail(lineNumber, `Write "${name}:" with the name of a sight (a stop that isn't a town): ${sights.join(', ')}.`);
                }

                event.sight = landmarks[index].name;
                event.stay = name;
            } else if (name === 'crew' || name === 'with') {
                // About one of the crew (who must be hired and alive, and becomes {name}),
                // or needing others along too
                const names = value.split(',').map((word) => word.trim()).filter(Boolean);
                const roster = crewData.roster.map((person) => person.name);

                for (const person of names) {
                    const match = roster.find((known) => known.toLowerCase() === person.toLowerCase());
                    if (!match) fail(lineNumber, `There's no one called "${person}" in the crew. Use one of: ${roster.join(', ')} (they're in data/crew.js).`);
                    if (name === 'crew') {
                        if (event.crew || names.length > 1) fail(lineNumber, 'An event can be about only one person. Put anyone else who has to be there on a "with:" line.');
                        event.crew = match;
                    } else {
                        event.with.push(match);
                    }
                }
            } else if (name === 'weather') {
                if (!value) fail(lineNumber, `Write "weather:" as one or more of: ${WEATHERS.join(', ')}.`);
                for (const kind of value.toLowerCase().split(',').map((word) => word.trim()).filter(Boolean)) {
                    if (!WEATHERS.includes(kind)) fail(lineNumber, `Write "weather:" as one or more of: ${WEATHERS.join(', ')}.`);
                    event.weather.push(kind);
                }
            } else if (name === 'weight') {
                if (!/^\d+$/.test(value) || parseInt(value) <= 0) fail(lineNumber, 'Write "weight:" as a whole number above zero, like "weight: 2".');
                event.weight = parseInt(value);
            } else if (name === 'once' || name === 'wild') {
                if (!['yes', 'no'].includes(value.toLowerCase())) fail(lineNumber, `Write "${name}: yes" or "${name}: no".`);
                event[name] = value.toLowerCase() === 'yes';
            } else if (name === 'after' || name === 'unless') {
                event[name].push(...parseFlags(value, lineNumber));
            } else if (name === 'sets') {
                if (!outcome) fail(lineNumber, '"sets:" must come after an outcome line.');
                outcome.sets.push(...parseFlags(value, lineNumber));
            } else if (name === 'needs') {
                if (choice && !outcome && choice.label) {
                    choice.needs.push(...parseAmounts(value, lineNumber, false));
                } else if (!event.choices.length) {
                    event.needs.push(...parseAmounts(value, lineNumber, false));
                } else {
                    fail(lineNumber, 'Put "needs:" right under the event title or right under a choice.');
                }
            } else if (name === 'picture') {
                if (!Object.prototype.hasOwnProperty.call(pictures, value)) {
                    fail(lineNumber, `There's no picture called "${value}". Use one of: ${Object.keys(pictures).join(', ')} (they're in data/pictures.js).`);
                }

                event.picture = value;
            } else if (name === 'fight') {
                if (!outcome) fail(lineNumber, '"fight:" must come after an outcome line (one starting with a chance like "100%").');

                const group = Object.keys(fightGroups).find((key) => key.toLowerCase() === value.toLowerCase().replace(/[ _-]/g, ''));

                if (!group) fail(lineNumber, `There's no fight called "${value}". Use one of: ${Object.keys(fightGroups).join(', ')} (they're in data/fights.js).`);

                outcome.fight = group;
            } else if (name === 'effects') {
                if (!outcome) fail(lineNumber, '"effects:" must come after an outcome line (one starting with a chance like "100%").');
                if (outcome.effects.length) fail(lineNumber, 'This outcome already has an "effects:" line. Put them all on one line, separated by commas.');
                outcome.effects = parseAmounts(value, lineNumber, true);
            }

            return;
        }

        if (line.startsWith('>')) {
            const label = line.slice(1).trim();

            if (!label) fail(lineNumber, 'Write the choice after ">".');
            if (label.length > MAX_LABEL) fail(lineNumber, `The choice "${label}" is too long. Keep it under ${MAX_LABEL} characters.`);
            if (event.choices.length && !event.choices[0].label) {
                fail(lineNumber, 'This event already has outcomes without a choice. Either give every outcome a choice above it, or remove the choices.');
            }

            event.choices.push({ label, needs: [], outcomes: [], line: lineNumber });
            return;
        }

        const check = line.match(/^if\s+([a-zA-Z]+)\s+(\d+)\s*:\s*(.*)$/i);

        if (check) {
            const stat = STATS[check[1].toLowerCase()];

            if (!stat || !SPECIAL[stat]) fail(lineNumber, 'After "if", use a S.P.E.C.I.A.L. stat, like "if perception 7:".');

            const value = parseInt(check[2]);

            if (value < 1 || value > 10) fail(lineNumber, 'S.P.E.C.I.A.L. stats go from 1 to 10.');
            if (!event.choices.length) event.choices.push({ label: '', needs: [], outcomes: [], line: lineNumber });

            const target = event.choices[event.choices.length - 1];

            if (target.outcomes.some((existing) => !existing.check)) fail(lineNumber, 'Put "if" outcomes before the ones with chances like "50%".');

            target.outcomes.push({ chance: 0, text: check[3].trim(), effects: [], sets: [], check: { stat, value }, line: lineNumber });
            return;
        }

        const chance = line.match(/^(\d+)\s*%\s*(.*)$/);

        if (chance) {
            if (!event.choices.length) event.choices.push({ label: '', needs: [], outcomes: [], line: lineNumber });

            event.choices[event.choices.length - 1].outcomes.push({
                chance: parseInt(chance[1]), text: chance[2].trim(), effects: [], sets: [], check: null, line: lineNumber,
            });
            return;
        }

        // Plain text: part of the scene or of the latest outcome
        if (outcome) {
            if (outcome.effects.length) {
                fail(lineNumber, 'This text comes after an "effects:" line. Move it above the effects, or start a new outcome with a chance like "50%".');
            }

            outcome.text = addText(outcome.text, line, paragraphBreak);
        } else if (choice) {
            fail(lineNumber, 'After a choice, start the outcome with its chance, like "100% What happens."');
        } else {
            event.scene = addText(event.scene, line, paragraphBreak);
        }
    });

    validate(events);
    return events;
}

function validate(events) {
    if (!events.length) throw new EventsError('events.txt has no events. Add at least one, starting with "=== Title".');

    const titles = new Set();
    const setFlags = new Set();

    for (const event of events) {
        if (titles.has(event.title.toLowerCase())) fail(event.line, `There are two events called "${event.title}". Give each a different title.`);

        titles.add(event.title.toLowerCase());

        if (!event.scene) fail(event.line, `The event "${event.title}" needs some scene text.`);
        if (!event.choices.length) fail(event.line, `The event "${event.title}" needs choices (">") or outcomes ("100% ...").`);
        if (event.choices.length > MAX_CHOICES) fail(event.choices[MAX_CHOICES].line, `An event can have up to ${MAX_CHOICES} choices.`);
        if (event.choices.every((choice) => choice.needs.length)) {
            fail(event.line, `Every choice in "${event.title}" has "needs:". Leave at least one choice anyone can pick, so the player is never stuck.`);
        }

        for (const choice of event.choices) {
            const specials = choice.needs.filter((need) => SPECIAL[need.stat]);

            if (specials.length > 1) fail(choice.line, 'A choice can check only one S.P.E.C.I.A.L. stat.');
            if (specials.length) choice.tag = `[${SPECIAL[specials[0].stat]} ${specials[0].value}]`;
            if (!choice.outcomes.length) fail(choice.line, `The choice "${choice.label}" needs at least one outcome, like "100% What happens."`);
            if (choice.outcomes.every((outcome) => outcome.check)) {
                fail(choice.line, `Under "${choice.label || event.title}", add at least one outcome with a chance (like "100% ...") for when nobody passes the check.`);
            }

            const total = choice.outcomes.reduce((sum, outcome) => sum + outcome.chance, 0);

            if (total !== 100) fail(choice.line, `The chances under "${choice.label || event.title}" add up to ${total}%. They need to add up to 100%.`);

            for (const outcome of choice.outcomes) {
                if (!outcome.text) fail(outcome.line, 'This outcome needs some text after the chance.');
                if (outcome.check) outcome.tag = `[${SPECIAL[outcome.check.stat]} ${outcome.check.value}]`;
                outcome.sets.forEach((flag) => setFlags.add(flag));
            }
        }
    }

    // Every memory an event waits for must be set somewhere, or it's probably misspelled
    for (const event of events) {
        // Radstorms and heat waves only happen in the Mojave
        const mojaveOnly = event.weather.length && event.weather.every((kind) => kind === 'radstorm' || kind === 'heat');

        if (mojaveOnly && event.maxMile < rules.mojaveMile) {
            fail(event.line, `The event "${event.title}" waits for ${event.weather.join(' or ')}, which only happens in the Mojave (mile ${rules.mojaveMile} on), but its "where:" ends before that.`);
        }

        for (const flag of [...event.after, ...event.unless]) {
            if (!setFlags.has(flag)) {
                fail(event.line, `The event "${event.title}" waits for the memory "${flag}", but no outcome ever sets it with "sets: ${flag}". Check the spelling.`);
            }
        }
    }
}

// ---- Playing events -------------------------------------------------------------

let allEvents = [];

export function setEvents(events) {
    allEvents = events;
}

const SUPPLIES = ['caps', 'food', 'water', 'ammo', 'stimpaks', 'radaway', 'brahmin', 'parts', 'wagon'];

function amountOf(state, stat) {
    if (SPECIAL[stat]) {
        const index = SPECIAL_INDEX[stat];
        return crew.members[crew.bestAt(state, index)].special[index];
    }

    return SUPPLIES.includes(stat) ? state[stat] : 0;
}

const hasNeeds = (state, needs) => needs.every((need) => amountOf(state, need.stat) >= need.value);

// "You need 20 rounds of ammo and 60 caps", or "Nobody has Charisma 7"
function needsText(needs) {
    const special = needs.find((need) => SPECIAL[need.stat]);

    if (special) {
        const name = special.stat[0].toUpperCase() + special.stat.slice(1);
        return fill(text.needsSpecial, { stat: name, n: special.value });
    }

    return text.needsPrefix + needs.map((need) => {
        const names = text.needNames[need.stat] || [need.stat, need.stat];
        return `${need.value} ${need.value === 1 ? names[0] : names[1]}`;
    }).join(' and ');
}

// Returns the index of an event that can happen right now, or -1 if none can
// Events the journey has seen are remembered by title, so adding or moving events in
// events.txt doesn't mix them up. Saves from before that used positions; convert them.
const keyOf = (event) => event.title.toLowerCase();

function rememberByTitle(state) {
    if (state.eventKeys === 'title') return;

    for (const field of ['eventSeen', 'eventGap']) {
        const old = state[field] || {};
        state[field] = {};

        for (const [key, value] of Object.entries(old)) {
            const event = /^\d+$/.test(key) ? allEvents[Number(key)] : null;
            state[field][event ? keyOf(event) : key] = value;
        }
    }

    state.eventKeys = 'title';
}

// story: only the crew's own stories (events with "crew:") that happen on the road, which
// are left out otherwise so the road's own events get those days; 'due': only the story
// parts whose stretch of road is nearly behind the caravan; 'owed': the same for the
// road's follow-up events (ones with "after:")
export function pickEvent(state, sight = null, stay = null, story = false) {
    rememberByTitle(state);

    const weights = allEvents.map((event) => {
        if (event.sight !== sight || event.stay !== stay) return 0;
        if ((story === true || story === 'due') && !event.crew) return 0;
        // 'owed': only follow-ups to something the player did, about to run out of road
        if (story === 'owed' && (event.crew || !event.after.length || event.maxMile - state.miles > rules.followUpUrgentMiles)) return 0;
        if (!story && !sight && event.crew) return 0;
        if (story === 'due' && event.maxMile - state.miles > rules.storyUrgentMiles) return 0;

        const key = keyOf(event);
        const weather = (state.weatherDay === state.day ? state.weather : null) || 'clear';
        let fits = (sight || (state.miles >= event.minMile && state.miles <= event.maxMile)) &&
            (!event.weather.length || event.weather.includes(weather)) &&
            !(event.once && state.eventSeen[key]) && !(state.eventGap[key] > 0) &&
            (!event.wild || state.wildWasteland) && hasNeeds(state, event.needs);

        for (const person of [event.crew, ...event.with]) {
            if (!person) continue;
            const index = crew.members.findIndex((member) => member.name === person);
            fits = fits && index >= 0 && state.crew[index].alive;
        }

        for (const memory of event.after) fits = fits && Boolean(state.memories[memory]);
        for (const memory of event.unless) fits = fits && !state.memories[memory];

        // A story part whose stretch of road is nearly behind you comes first
        const closing = story ? 1 + 60 / Math.max(event.maxMile - state.miles, 4) : 1;

        // An event written for this stretch of the road comes before the ones that could be anywhere
        const local = !story && !sight && event.maxMile - event.minMile <= rules.localEventMiles ? rules.localEventBoost : 1;

        return fits ? event.weight * closing * local * (event.after.length ? rules.followUpBoost : 1) * (event.weather.length ? rules.weatherEventBoost : 1) : 0;
    });

    const total = weights.reduce((sum, weight) => sum + weight, 0);

    if (!total) return -1;

    // (the weights can be fractions, so the roll is too)
    let roll = Math.random() * total;

    for (let index = 0; index < weights.length; ++index) {
        if (roll < weights[index]) return index;
        roll -= weights[index];
    }

    return -1;
}

// Whether a part of someone's story is about to run out of road
export const storyDue = (state) => pickEvent(state, null, null, 'due') >= 0;

// A follow-up event that's about to run out of road, or -1
export const followUpOwed = (state) => pickEvent(state, null, null, 'owed');

function rollOutcome(state, choice) {
    for (const outcome of choice.outcomes) {
        if (outcome.check && amountOf(state, outcome.check.stat) >= outcome.check.value) {
            return { outcome, victim: crew.bestAt(state, SPECIAL_INDEX[outcome.check.stat]) };
        }
    }

    let roll = rand(100);
    const chances = choice.outcomes.filter((outcome) => outcome.chance > 0);

    for (const outcome of chances) {
        if (roll < outcome.chance) return { outcome, victim: null };
        roll -= outcome.chance;
    }

    return { outcome: chances[chances.length - 1], victim: null };
}

const signed = (value) => (value > 0 ? `+${value}` : `−${Math.abs(value)}`);

// Applies an outcome's effects and describes what changed, one line per change
export function applyEffects(state, effects, victim) {
    const lines = [];
    const victimMember = state.crew[victim];
    const victimName = crew.members[victim].name;
    let daysLost = 0;
    let milesChange = 0;

    for (const effect of effects) {
        const { stat, value } = effect;

        if (stat === 'days') {
            daysLost += value;
        } else if (stat === 'miles') {
            milesChange += value;
        } else if (stat === 'health') {
            // The lines say what actually changed, not what was asked for
            const living = state.crew.filter((member) => member.alive);
            const before = living.reduce((sum, member) => sum + member.health, 0);
            state.crew.forEach((member) => crew.changeHealth(member, value, 'violence'));
            const change = living.length ? Math.round((living.reduce((sum, member) => sum + member.health, 0) - before) / living.length) : 0;

            if (change) lines.push(`${text.effectNames.health} ${signed(change)}`);
        } else if (stat === 'hurt') {
            const before = victimMember.health;
            crew.changeHealth(victimMember, value, 'violence');

            if (victimMember.health !== before) lines.push(`${victimName}: ${text.effectNames.hurt} ${signed(victimMember.health - before)}`);
        } else if (stat === 'rads') {
            const before = state.crew.reduce((sum, member) => sum + (member.rads || 0), 0);
            state.crew.forEach((member, index) => crew.addRads(member, value, index));
            const after = state.crew.reduce((sum, member) => sum + (member.rads || 0), 0);

            if (after !== before) lines.push(`${text.effectNames.rads} ${signed(value)}`);
        } else if (CONDITIONS.has(stat)) {
            const already = victimMember[stat];
            victimMember[stat] = true;
            const line = { injured: 'nowInjured', sick: 'nowSick', addicted: 'nowAddicted' }[stat];

            if (victimMember.alive && !already) lines.push(withName(crewData[line], victimName));
        } else if (SUPPLIES.includes(stat)) {
            const old = state[stat];
            state[stat] = clamp(old + value, 0, stat === 'wagon' ? 100 : 99999);

            if (state[stat] !== old) lines.push(`${text.effectNames[stat]} ${signed(state[stat] - old)}`);
        }
    }

    if (fixWagon(state)) lines.push(text.msgWagonFixed);

    // Lost a brahmin? Whatever the rest can't carry is left by the road, biggest pile first
    let over = cargoUsed(state) - cargoCapacity(state);

    if (over > 0) {
        lines.push(fill(text.effectCargoLeft, { n: over }));

        while (over > 0) {
            const biggest = state.goods.indexOf(Math.max(...state.goods));
            --state.goods[biggest];
            --over;
        }
    }

    if (milesChange) {
        // Stay between the last stop and the next one
        const old = state.miles;
        const low = landmarks[state.nextLandmark - 1].mile;
        const high = Math.max(landmarks[state.nextLandmark].mile - 1, low);
        state.miles = clamp(state.miles + milesChange, low, high);

        if (state.miles !== old) lines.push(`${text.effectNames.miles} ${signed(state.miles - old)}`);
    }

    if (daysLost) {
        let lost = 0;

        for (; lost < daysLost && checkStatus(state) === 'traveling'; ++lost) advanceDay(state, true);

        if (lost) lines.push(lost === 1 ? text.eventDayLost : fill(text.eventDaysLost, { n: lost }));
    }

    return lines;
}

// Shows the event, lets the player choose, and applies the outcome.
// ui supplies pages() and choose(); sound supplies the effects; fight(name)
// plays out a fight when the outcome has one.
// An event's title, for a save to remember it by; and finding it again from that (or from
// its place in the file, for older saves). -1 if it's gone, or is about someone not hired.
export const eventTitle = (index) => allEvents[index]?.title ?? null;

export function eventNamed(saved) {
    const index = typeof saved === 'number' ? saved : allEvents.findIndex((event) => event.title === saved);
    const event = allEvents[index];
    if (!event) return -1;
    return [event.crew, ...event.with].every((name) => !name || crew.members.some((member) => member.name === name)) ? index : -1;
}

// onOutcome(page) is called once the outcome is decided and its effects applied, before
// it's shown, with what a reloaded journey needs to show it again: { title, body, lines, fight }
export async function runEvent(ui, sound, state, index, fight, onOutcome = null) {
    const event = allEvents[index];

    // Keep this event from coming right back
    for (const key of Object.keys(state.eventGap)) {
        if (state.eventGap[key] > 0) --state.eventGap[key];
    }

    rememberByTitle(state);
    state.eventSeen[keyOf(event)] = true;
    state.eventGap[keyOf(event)] = rules.eventRepeatGap;
    sound.play('alert');

    // The crew member this event happens to, if it names anyone with {name}: the one it's
    // about, for someone's own story
    let victim = event.crew ? crew.members.findIndex((member) => member.name === event.crew) : crew.pickVictim(state);
    const region = state.miles >= rules.vegasMile ? 'vegas' : state.miles >= rules.mojaveMile ? 'mojave' :
        state.miles >= rules.highwayMile ? 'highway' : 'california';
    // The picture shows the weather of the day the event came up on
    const lastDay = state.weatherDay === state.day - 1;
    const weather = lastDay ? state.weather || (state.yesterday === 'rain' ? 'wet' : null) : null;
    // At a sight, the picture shows the place itself standing behind the scene
    const sight = event.sight ? landmarks.find((place) => place.name === event.sight) : null;
    const subject = event.crew ? crew.members.find((member) => member.name === event.crew)?.art ?? null : null;
    const partner = event.with.length ? crew.members.find((member) => member.name === event.with[0])?.art ?? null : null;
    const picture = { name: event.picture, region, weather, landmark: sight ? sight.art : null, subject, partner };
    const scene = withName(event.scene, crew.members[victim].name);
    const hasChoices = event.choices.length > 1 || event.choices[0].label;
    let choice = event.choices[0];
    let body = '';

    if (hasChoices) {
        const picked = await ui.choose({
            heading: event.title,
            text: scene,
            picture,
            prompt: text.eventPrompt,
            options: event.choices.map((option) => {
                const allowed = hasNeeds(state, option.needs);
                return {
                    label: (option.tag ? option.tag + ' ' : '') + option.label,
                    disabled: !allowed,
                    note: allowed ? '' : needsText(option.needs),
                };
            }),
        });
        choice = event.choices[picked];

        // A stat check names whoever passed it
        const special = choice.needs.find((need) => SPECIAL[need.stat]);

        if (special && !event.crew) victim = crew.bestAt(state, SPECIAL_INDEX[special.stat]);
    } else {
        body = scene + '\n\n';
    }

    const rolled = rollOutcome(state, choice);

    if (rolled.victim !== null && !event.crew) victim = rolled.victim;

    const outcome = rolled.outcome;
    body += (outcome.tag ? outcome.tag + ' ' : '') + withName(outcome.text, crew.members[victim].name);

    for (const memory of outcome.sets) state.memories[memory] = true;

    const lines = applyEffects(state, outcome.effects, victim);

    // Gunfire if bullets were spent, the Geiger counter if anyone took rads
    if (outcome.effects.some((effect) => effect.stat === 'ammo' && effect.value < 0)) {
        sound.play('gunshot');
    } else if (outcome.effects.some((effect) => effect.stat === 'rads' && effect.value > 0)) {
        sound.play('geiger');
    }

    // Whoever the outcome is about, if it names them
    const name = crew.members[victim].name;
    const who = event.crew || body.includes(name) ? { frame: crew.portraitFrame(state, victim), name } : null;
    onOutcome?.({ title: event.title, body, lines, fight: outcome.fight || null });
    await ui.pages(event.title, body, lines, picture, who);

    if (outcome.fight && checkStatus(state) === 'traveling') await fight(outcome.fight);
}
