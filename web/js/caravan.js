// The caravan's state (supplies, crew, position) and what happens to it each day.

import * as rules from '../data/rules.js';
import * as text from '../data/text.js';
import { landmarks } from '../data/trail.js';
import { goods } from '../data/market.js';
import * as crew from './crew.js';
import { pickEvent, storyDue, followUpOwed } from './events.js';
import { fill, rand, randRange } from './util.js';

export const trailLength = landmarks[landmarks.length - 1].mile;

// How many different loads a brahmin can carry, in brahmin_loads_hd.png: barrels,
// crates, hay, sacks with a lantern, and a mixed pile
export const BRAHMIN_LOADS = 5;

// A load for each brahmin, picked at random at the start of a journey
export const newLoads = () => [0, 1, 2].map(() => rand(BRAHMIN_LOADS));

// And a hide for each: red, brown, or pink, in brahmin_hd.png
export const BRAHMIN_HIDES = 3;
export const newHides = () => [0, 1, 2].map(() => rand(BRAHMIN_HIDES));

// A new journey, with the crew that's set (crew.setCrew); `hired` keeps their names
export function newCaravan() {
    return {
        hired: crew.members.map((member) => member.name),
        day: 1,
        miles: 0,
        nextLandmark: 1,                // index into landmarks
        crew: crew.members.map(() => crew.newMember()),
        caps: rules.startingCaps,
        food: 0,                        // pounds
        water: 0,                       // bottles
        ammo: 0,
        stimpaks: 0,
        radaway: 0,
        brahmin: 0,
        loads: newLoads(),              // which load each brahmin carries (see BRAHMIN_LOADS)
        hides: newHides(),              // each brahmin's color: red, brown, or pink
        parts: 0,
        wagon: 100,                     // condition, 0 to 100
        goods: goods.map(() => 0),      // crates of each trade good
        pace: rules.defaultPace,
        rations: rules.defaultRations,
        wildWasteland: false,
        memories: {},                   // choices events remember, set with "sets:"
        eventSeen: {},                  // by event title
        eventGap: {},                   // events left before each one can happen again, by title
        eventKeys: 'title',
    };
}

export const milesToNextLandmark = (state) => landmarks[state.nextLandmark].mile - state.miles;

// Sights are passed on the road without stopping; the day only ends early at a town
// (or New Vegas), or at a sight the player chose to stop at
export const isSight = (index) => index > 0 && index < landmarks.length - 1 && !landmarks[index].town;

export function nextTown(state) {
    let index = state.nextLandmark;
    while (isSight(index)) ++index;
    return index;
}

// The town the caravan is still in (it hasn't set out yet), or -1
export function atTown(state) {
    const index = state.nextLandmark - 1;
    return index >= 0 && landmarks[index].town && landmarks[index].mile === state.miles ? index : -1;
}

// The sight the caravan is stopped at, or -1 if it's out on the open road
export function atSight(state) {
    const index = state.nextLandmark - 1;
    return isSight(index) && landmarks[index].mile === state.miles ? index : -1;
}

// ---- Weather ----------------------------------------------------------------------------
// Each travel day has its weather, rolled when the day starts (see rules.js). It's
// kept in the save with the day it belongs to.

export const todaysWeather = (state) => (state.weatherDay === state.day ? state.weather : null);

// Whether the road is still wet from yesterday's rain (puddles, but no rain)
export const groundWet = (state) => state.weatherDay === state.day && state.yesterday === 'rain' && !state.weather;

function rollWeather(state) {
    const mojave = state.miles >= rules.mojaveMile;

    if (rand(100) < (mojave ? rules.dustChanceMojave : rules.dustChanceCalifornia)) return 'dust';
    if (rand(100) < (mojave ? rules.rainChanceMojave : rules.rainChanceCalifornia)) return 'rain';
    if (mojave && rand(100) < rules.radstormChanceMojave) return 'radstorm';
    if (mojave && rand(100) < rules.heatChanceMojave) return 'heat';
    return null;
}

// The weather coming today, shown on the trail menu so the player can plan around
// it. It's rolled once per day, ahead of time, and kept in the save.
export function forecast(state) {
    if (state.weatherDay === state.day) return state.weather;

    if (state.forecastDay !== state.day) {
        state.forecastDay = state.day;
        state.forecast = rollWeather(state);
    }

    return state.forecast;
}

// Starts a day: sets in its weather (once per day, even if the wagon stops and goes
// on) and applies what it does right away. Returns { message, icon } to announce it.
// sheltered: the crew is resting in camp, under the tarps, out of a radstorm.
export function startDay(state, sheltered = false) {
    const none = { message: '', icon: null };

    if (state.weatherDay === state.day) return none;

    const coming = forecast(state);
    state.yesterday = state.weatherDay === state.day - 1 ? state.weather : null;
    state.weatherDay = state.day;
    state.weather = coming;

    // A tally for the end of the journey
    if (coming) {
        state.weatherLog = state.weatherLog || {};
        state.weatherLog[coming] = (state.weatherLog[coming] || 0) + 1;
    }

    if (state.weather === 'radstorm' && sheltered) return { message: text.weatherRadstormSheltered, icon: 'radiation' };

    if (state.weather === 'rain') {
        const water = crew.living(state) * rules.rainWater;
        state.water += water;
        return { message: fill(text.weatherRain, { n: water }), icon: 'water' };
    }

    if (state.weather === 'radstorm') {
        const [low, high] = rules.radstormRads;
        const rads = randRange(low, high + 1);
        state.crew.forEach((member, index) => crew.addRads(member, rads, index));
        return { message: fill(text.weatherRadstorm, { n: rads }), icon: 'radiation' };
    }

    if (state.weather === 'dust') return { message: text.weatherDust, icon: null };
    if (state.weather === 'heat') return { message: text.weatherHeat, icon: 'water' };
    return none;
}

// "3 dust storms, a day of rain and a radstorm", for the end of the journey, or ''
export function weatherTally(state) {
    const parts = Object.entries(text.weatherTallyNames)
        .filter(([kind]) => state.weatherLog?.[kind])
        .map(([kind, [one, many]]) => (state.weatherLog[kind] === 1 ? one : fill(many, { n: state.weatherLog[kind] })));

    if (!parts.length) return '';

    const list = parts.length > 1 ? `${parts.slice(0, -1).join(', ')} and ${parts[parts.length - 1]}` : parts[0];
    return fill(text.weatherTally, { list });
}

export function dailyMiles(state) {
    const speed = rules.brahminSpeedPercent[Math.min(state.brahmin, 3)];
    const weather = rules.weatherMiles[todaysWeather(state)] ?? 100;
    let miles = Math.floor(rules.paces[state.pace].miles * speed / 100 * weather / 100);

    if (miles > 0) {
        miles += randRange(-rules.dailyMilesWobble, rules.dailyMilesWobble + 1);
    }

    return Math.max(miles, 0);
}

// Today's miles, rolled once and kept, so the scene can count them down on the HUD and
// the day ends exactly where it said. Rolled again if what sets them changes (pace,
// brahmin, weather), and never past the next town.
export function milesToday(state) {
    const key = `${state.day}:${state.pace}:${Math.min(state.brahmin, 3)}:${todaysWeather(state) || ''}`;

    if (state.milesKey !== key) {
        state.milesKey = key;
        state.milesRoll = dailyMiles(state);
    }

    return Math.max(Math.min(state.milesRoll, landmarks[nextTown(state)].mile - state.miles), 0);
}

// How far a full day's travel would take the caravan, not stopping at a town. On the day
// it reaches a town, it gets there partway through the day, at this pace.
export function dayPace(state) {
    milesToday(state);
    return state.milesRoll;
}

// Uses a spare part if the wagon has broken down. Returns true if it did.
export function fixWagon(state) {
    if (state.wagon > 0) return false;

    state.wagon = 0;

    if (state.parts === 0) return false;

    --state.parts;
    state.wagon = 100;
    return true;
}

// Whether the journey can go on: 'traveling', or how it ended
export function checkStatus(state) {
    if (!state.crew[0].alive || crew.living(state) === 0) return 'died';
    if (state.wagon <= 0) return 'stranded';
    if (state.brahmin <= 0) return 'noBrahmin';
    return 'traveling';
}

// Moves the caravan through one day, either traveling or resting. stopAt is a sight the
// player asked to stop at today; the day's travel ends there.
export function advanceDay(state, resting, stopAt = -1) {
    const result = {
        message: '', icon: null, stop: false, reachedLandmark: false, landmark: 0, event: -1, death: false,
        result: 'traveling', passed: [],
    };
    const pace = rules.paces[state.pace];
    const ration = rules.rations[state.rations];
    const oldLevel = crew.healthLevel(crew.averageHealth(state));

    // Eating and drinking
    const mouths = crew.living(state);
    const foodNeeded = mouths * ration.food;
    const thirst = todaysWeather(state) === 'heat' ? rules.heatThirst : 0;          // even resting in the shade
    const waterNeeded = mouths * ((resting ? 1 : pace.water) + thirst);
    const starving = state.food < foodNeeded;
    const parched = state.water < waterNeeded;
    const foodJustRanOut = starving && state.food > 0;
    const waterJustRanOut = parched && state.water > 0;
    state.food = Math.max(state.food - foodNeeded, 0);
    state.water = Math.max(state.water - waterNeeded, 0);

    if (resting) result.message = text.msgRested;

    // Everyone's health, one by one
    const health = crew.dailyHealth(state, resting, starving, parched);

    if (crew.healthLevel(crew.averageHealth(state)) > oldLevel) {
        Object.assign(result, { message: text.msgWeaker, icon: 'weak', stop: true });
    }

    if (starving) {
        Object.assign(result, { message: text.msgNoFood, icon: 'food' });
        result.stop = result.stop || foodJustRanOut;
    }

    if (parched) {
        Object.assign(result, { message: text.msgNoWater, icon: 'water' });
        result.stop = result.stop || waterJustRanOut;
    }

    if (health.message) {
        Object.assign(result, { message: health.message, icon: health.icon, stop: true });
    }

    if (state.crew.some((member) => member.justDied)) {
        result.death = true;
        result.stop = true;
    }

    // Moving and wagon wear
    if (!resting) {
        state.wagon -= pace.wagonWear;

        if (fixWagon(state)) {
            Object.assign(result, { message: text.msgWagonFixed, icon: 'wagon', stop: true });
        }
    }

    // Falling on the final stretch still counts if today's miles reach New Vegas (you're
    // revived on arrival, below); otherwise the caravan only moves while it can go on
    const status = checkStatus(state);
    const lastLegs = status === 'died' && state.crew[0].justDied && state.nextLandmark === landmarks.length - 1 &&
        state.wagon > 0 && state.brahmin > 0;

    if (!resting && (status === 'traveling' || lastLegs)) {
        const stopping = isSight(stopAt) && landmarks[stopAt].mile > state.miles;
        const miles = stopping ? Math.min(milesToday(state), landmarks[stopAt].mile - state.miles) : milesToday(state);
        const reaches = miles >= milesToNextLandmark(state);
        state.miles += lastLegs && !reaches ? 0 : miles;

        // Sights along today's road go by, unless this is the one to stop at
        while (isSight(state.nextLandmark) && landmarks[state.nextLandmark].mile <= state.miles &&
            !(stopping && state.nextLandmark === stopAt)) {
            result.passed.push(state.nextLandmark++);
        }

        if (milesToNextLandmark(state) === 0) {
            result.reachedLandmark = true;
            result.landmark = state.nextLandmark;
            result.stop = true;

            if (state.nextLandmark === landmarks.length - 1) {
                result.result = 'arrived';
            } else {
                ++state.nextLandmark;
            }
        }
    }

    if (result.result === 'arrived') {
        // Reaching New Vegas on your last legs still counts
        const you = state.crew[0];

        if (you.justDied) {
            Object.assign(you, { alive: true, justDied: false, health: 1 });
        }
    } else {
        result.result = checkStatus(state);
    }

    if (result.result !== 'traveling') result.stop = true;

    // A part of someone in the crew's own story, when one is ready: by chance, if none came
    // up lately, or for certain if its stretch of road is about to run out. It can come the
    // day you reach a town too, after the town (that evening)
    const calm = !resting && (!result.stop || (result.reachedLandmark && result.result === 'traveling' && !result.death));
    const turn = state.day - (state.storyDay ?? -99) >= rules.storyGapDays && rand(100) < rules.storyChance;
    const due = calm && storyDue(state);
    if (calm && (due || turn)) {
        result.event = pickEvent(state, null, null, due ? 'due' : true);
        if (result.event >= 0) {
            result.stop = true;
            state.storyDay = state.day;
        }
    }

    // Otherwise, what a choice earlier on the road set up, if its stretch is nearly over
    // (the evening you reach a town will do); or a chance of something else on the road
    const owed = calm && result.event < 0 ? followUpOwed(state) : -1;

    if (owed >= 0) {
        result.event = owed;
        result.stop = true;
    } else if (!resting && !result.stop && rand(100) < rules.eventChance) {
        result.event = pickEvent(state);
        result.stop = result.event >= 0;
    }

    ++state.day;
    return result;
}

export function cargoUsed(state) {
    return state.goods.reduce((total, crates) => total + crates, 0);
}

export const cargoCapacity = (state) => state.brahmin * rules.cargoPerBrahmin;
