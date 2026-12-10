// The animated scene: the caravan crossing the wasteland (or camped around a
// fire), drawn as pixel art on a 432x200 canvas, with the HUD, crew cards,
// banners, and speech bubbles as crisp text on top.

import * as rules from '../data/rules.js';
import * as text from '../data/text.js';
import * as crewData from '../data/crew.js';
import { landmarks } from '../data/trail.js';
import { images, drawFrame, drawFrameHD } from './assets.js';
import { dateText } from './calendar.js';
import * as crew from './crew.js';
import { dayPace, isSight, milesToNextLandmark, newLoads, newHides, todaysWeather, groundWet } from './caravan.js';
import { escapeHtml, fill, pick, rand, randRange } from './util.js';
import { drawGlyph } from './map.js';
import { drawCrewPortrait, portraitKey } from './portrait.js';
import { CAMP, lightAt, rgba } from './lighting.js';
import { Weather } from './weather.js';
import * as audio from './audio.js';

export const WIDTH = 432;
export const HEIGHT = 200;

// The canvas has twice as many pixels as the game's 432x200 layout, so finer
// art can be drawn at half size. Everything is positioned in layout pixels.
export const SCALE = 2;
const BG_WIDTH = 512;

// How fast each layer scrolls, in pixels per second. Farther layers move slower.
const SPEEDS = { ridge: 3, far: 9, mid: 21, near: 66, front: 114 };

// Kept between scenes so the scenery picks up where it left off
const scroll = { ridge: 0, far: 0, mid: 0, near: 0, front: 0 };

// Where the caravan stands while traveling (top-left corners, in layout pixels).
// The walkers follow the wagon in single file, Big Tom drives from the seat,
// and Juno scouts out front.
const WAGON = { x: 136, y: 118 };
const WAGON_SIZE = { width: 144, height: 80, frames: 4 };           // in wagon_hd.png
// wagon_hd.png holds, for each wear (clean, worn, battered), 4 swings of the lantern and
// pots, each with the 4 wheel frames
const WAGON_SWINGS = 4;
const WAGON_WEARS_AT = 3;                                              // wears before the parked frames
let vignette = null;                                                  // drawn once, shared by every scene
const BRAHMIN_POSES = 8;                                              // frames per hide and per load
const LOAD_WITH_LANTERN = 3;                                          // sacks, with a lantern on a pole
const BRAHMIN = [{ x: 204, y: 124 }, { x: 240, y: 124 }, { x: 222, y: 120 }];
const BRAHMIN_SIZE = { width: 80, height: 64 };                     // in brahmin_hd.png
export const CREW_X = [120, 300, 199, 102, 84];      // centers, in crew.js order
export const CREW_Y = 136;
const CARAVAN_TOP = 76;              // the caravan, crew and anyone on the road are all below this line
const FIRE_TOP = 30;                 // and the campfire's smoke and glow below this one
export const DRIVER = 2;                             // the second hand hired rides on the wagon seat
const DRIVER_Y = 114;
const CREW_SIZE = { width: 32, height: 64, frames: 11 };             // in crew_hd.png

// Who you pass on the road, by region: each is a little group walking the other way, in
// extras_hd.png's kinds (see EXTRA_KINDS). A dog trots along a little ahead of its owner.
const PASSERSBY = {
    california: [['trooper', 'trooper'], ['caravaneer'], ['wanderer', 'dog'], ['prospector'], ['follower'], ['trooper', 'mp']],
    highway: [['trooper', 'trooper'], ['caravaneer'], ['wanderer', 'dog'], ['prospector'], ['follower']],
    mojave: [['trooper', 'trooper'], ['caravaneer'], ['wanderer', 'dog'], ['prospector'], ['khan', 'khan'], ['mp']],
    vegas: [['caravaneer'], ['wanderer', 'dog'], ['prospector']],
};
const EXTRA_KINDS = ['trooper', 'mp', 'khan', 'legionary', 'vulpes', 'paladin', 'follower', 'prospector', 'caravaneer', 'wanderer', 'dog'];
const PASSERBY_WALK = 16;          // their own walking pace, in pixels per second
const PASSERBY_Y = CREW_Y - 9;     // on the far side of the road, behind the caravan
const POSE_STAND = 8;
const POSE_SIT = 9;
const POSE_AIM = 10;
const AIM_SECONDS = 0.45;

// Where harness and reins attach, relative to each sprite's top-left corner
const WAGON_TONGUE = { x: 71, y: 28.5 };
const BRAHMIN_YOKE = { x: 28, y: 15 };
const BRAHMIN_HEAD = { x: 32, y: 14 };
const DRIVER_HANDS = { x: 13, y: 18 };

// Where everything stands at camp
const CAMP_FIRE = { x: 220, y: 134 };
const CAMP_WAGON = { x: 34, y: 118 };
const CAMP_CREW_X = [206, 262, 280, 186, 248];
const CAMP_CREW_Y = [0, -2, -4, 3, 5];
const CAMP_SITTING = [2, 3];                     // who sits by the fire (by crew.js order)
const CAMP_BRAHMIN_X = [314, 352, 290];

// Landmarks appear on the horizon this many miles out, and grow as you approach
const LANDMARK_RANGE = 40;
const LANDMARK_ARRIVAL_X = 250;
const LANDMARK_PIXELS_PER_MILE = 4;
const LANDMARK_BASE_Y = 120;
const LANDMARK_BEHIND = 30;          // miles a stop stays in sight after you leave it

// Landmarks redrawn at the finer resolution, by their art number in trail.js:
// the picture, its size, and how big it is on arrival (1 would be half the
// picture's size; smaller keeps tall ones clear of the HUD), and optionally a
// picture of its lights, which glow at dusk and night
export const LANDMARK_HD = {
    0: { name: 'landmark_shady_sands', width: 240, height: 256, arrival: 0.7, lights: 'landmark_shady_sands_lights' },
    1: { name: 'landmark_necropolis', width: 240, height: 256, arrival: 0.7, lights: 'landmark_necropolis_lights' },
    2: { name: 'landmark_hub', width: 240, height: 256, arrival: 0.7, lights: 'landmark_hub_lights' },
    3: { name: 'landmark_baker', width: 120, height: 256, arrival: 0.64, lights: 'landmark_baker_lights' },
    4: { name: 'landmark_outpost', width: 240, height: 256, arrival: 0.7 },
    6: { name: 'landmark_sloan', width: 240, height: 256, arrival: 0.7, lights: 'landmark_sloan_lights' },
    8: { name: 'landmark_goodsprings', width: 240, height: 256, arrival: 0.7, lights: 'landmark_goodsprings_lights' },
    9: { name: 'landmark_novac', width: 240, height: 256, arrival: 0.74, lights: 'landmark_novac_lights' },
    5: { name: 'landmark_primm', width: 240, height: 256, arrival: 0.7, lights: 'landmark_primm_lights' },
    10: { name: 'landmark_junktown', width: 240, height: 256, arrival: 0.7, lights: 'landmark_junktown_lights' },
    11: { name: 'landmark_dayglow', width: 240, height: 256, arrival: 0.7, lights: 'landmark_dayglow_lights' },
    13: { name: 'landmark_searchlight', width: 240, height: 256, arrival: 0.7, lights: 'landmark_searchlight_lights' },
    12: { name: 'landmark_nipton', width: 240, height: 256, arrival: 0.7, lights: 'landmark_nipton_lights' },
};

// The Milky Way, drawn once and shared by every scene
let milkyWay = null;

const STARS = [
    [12, 8], [40, 30], [66, 12], [92, 44], [118, 20], [146, 6], [170, 36], [198, 16], [224, 48], [250, 10],
    [276, 28], [300, 8], [326, 40], [350, 18], [378, 34], [404, 10], [424, 42], [30, 58], [134, 62], [210, 66],
    [290, 60], [370, 64], [58, 74], [314, 76],
];

// Big clouds drifting across the sky: x, y, shape, speed
const CLOUD_STARTS = [[-20, -4, 0, 3], [150, 12, 1, 4.5], [330, -8, 2, 3.5], [70, 16, 4, 1.6], [250, 6, 3, 2.4], [400, 28, 5, 1.9]];
const CLOUD_WIDTH = 160;
const CLOUD_HEIGHT = 56;
const CLOUD_BOTTOM = 96;             // no cloud hangs lower than this

const BANNER_ICONS = { skull: 0, radiation: 1, water: 2, food: 3, wagon: 4, weak: 5 };

// Frames in hud_icons.png
const HUD_ICONS = ['gear', 'food', 'water', 'ammo', 'meds', 'caps', 'sun', 'moon', 'dust', 'heat', 'health', 'rads', 'rain', 'radstorm'];

// A small canvas showing one HUD icon
function hudIcon(name, className = 'hud-icon') {
    const icon = document.createElement('canvas');
    icon.width = 16;
    icon.height = 16;
    icon.className = className;
    drawFrame(icon.getContext('2d'), 'hud_icons', 16, 16, HUD_ICONS.indexOf(name), 0, 0);
    return icon;
}

// The temperature, going by region, time of day, and weather
function temperature(region, dayProgress, weather) {
    const [night, day] = region === 'california' ? rules.temperatureCalifornia : rules.temperatureMojave;
    const warmth = Math.max(0, Math.sin(Math.PI * (dayProgress - 0.1) / 0.85));
    const extra = { heat: rules.temperatureHeatWave, dust: rules.temperatureDust, rain: rules.temperatureRain, radstorm: rules.temperatureRadstorm }[weather] || 0;
    return Math.round(night + (day - night) * warmth + extra * warmth);
}

// Where the fire's light comes from at camp
const FIRE_LIGHT = { x: CAMP_FIRE.x + 16, y: CAMP_FIRE.y + 20 };
const FIRE_GROUND = CAMP_FIRE.y + 28;           // where the fire's stones sit on the ground
const CREW_FOOT = 29;                            // from the top of a crew sprite to its feet
const NIGHT_SHADE = [6, 8, 26];

// Dark shapes that slide past in front (frames in framing.png, drawn at double
// size so they feel close): which frames each region uses, how tall each is,
// and how fast they pass
const FRAMING = { california: [0, 2, 3, 4, 5, 4, 0], mojave: [0, 1, 3, 4, 1, 0, 4], vegas: [0, 3, 5, 4, 1, 3] };

// The approach to New Vegas: the skyline rises over the horizon and drifts
// toward the middle as the miles run down, and the Welcome sign passes by in
// the last few miles. Sizes are in the pictures, which are drawn at half size;
// positions are where each stands on arrival, and how far it moves per mile.
const SKYLINE = { width: 360, height: 220, arrivalX: 150, pixelsPerMile: 3, y: 22, sinkPerMile: 1.2 };
const WELCOME = { width: 128, height: 160, arrivalX: 66, pixelsPerMile: 14, y: 44, sinkPerMile: 0 };
const FRAMING_WIDTH = 112;
const FRAMING_HEIGHT = 128;
const FRAMING_SCALE = 2;
const FRAMING_SPEED = 170;
const FRAMING_SINK = [34, 30, 26, 28, 34, 30];     // how far each sits below the bottom edge

// Fixed framing at camp: frame, x
const CAMP_FRAMING = [[0, -70], [2, 340]];

// A flock crosses the sky every so many seconds, at this many pixels a second
const FLOCK_LAP = 55;
const FLOCK_SPEED = 11;

// Vultures circling far off: center x, center y, radius, speed
const BIRDS = [[300, 36, 22, 0.5], [318, 44, 14, -0.7]];

const u = (n) => `calc(var(--u) * ${n})`;

export class Scene {
    // options.camp: the crew around a campfire at night, with no HUD
    // options.logo: draw the title logo at the top
    // options.stopped: the caravan halted on the trail (for hunting and fights),
    //   with only the crew cards on the HUD and no chatter
    // options.weather: show the day's weather even though stopped (hunting)
    constructor(canvas, hud, state, options = {}) {
        this.canvas = canvas;
        this.context = canvas.getContext('2d');
        this.context.setTransform(SCALE, 0, 0, SCALE, 0, 0);
        this.context.imageSmoothingEnabled = false;
        this.hud = hud;
        this.camp = Boolean(options.camp);
        this.logo = Boolean(options.logo);
        this.stopped = Boolean(options.stopped);
        this.showWeather = !this.stopped || Boolean(options.weather);
        this.time = 0;
        this.dayProgress = 0;
        this.weather = null;
        this.air = new Weather(null);
        this.sparks = [0, 1, 2, 3, 4].map((index) => ({ y: CAMP_FIRE.y + 8 - index * 9, x: 0 }));
        this.clouds = CLOUD_STARTS.map(([x, y, shape, speed]) => ({ x, y, shape, speed }));
        this.smoke = [];
        this.framing = this.camp ? CAMP_FRAMING.map(([frame, x]) => ({ frame, x })) : [];
        this.framingWait = randRange(20, 60) / 10;
        this.smokeWait = 0;
        this.layer = document.createElement('canvas');
        this.layer.width = WIDTH * SCALE;
        this.layer.height = HEIGHT * SCALE;
        this.layerContext = this.layer.getContext('2d');
        this.layerContext.setTransform(SCALE, 0, 0, SCALE, 0, 0);
        this.layerContext.imageSmoothingEnabled = false;
        this.bannerTime = 0;
        this.bannerQueue = [];
        this.bubbleTime = 0;
        this.bubbleWait = 1.5;
        this.lines = [];
        this.state = state;
        this.buildHud();
        this.newDay(state);
    }

    // ---- The HUD, crew cards, banners, and bubbles (crisp text over the canvas) --------

    buildHud() {
        const hud = this.hud;
        hud.innerHTML = '';
        hud.hidden = false;

        const make = (className, parent = hud) => {
            const element = document.createElement('div');
            element.className = className;
            parent.appendChild(element);
            return element;
        };

        this.banner = make('banner hud-box');
        this.banner.hidden = true;
        this.bubble = make('bubble');
        this.bubble.hidden = true;

        if (this.camp) return;

        this.cards = make('cards');
        this.buildCards(make);

        if (this.stopped) return;

        // Top left: the date and region, and the weather
        const when = make('hud-box hud-when');
        const dateCell = make('hud-cell', when);
        dateCell.appendChild(hudIcon('gear', 'hud-icon gear'));
        const dateLines = make('hud-lines', dateCell);
        this.date = make('hud-big', dateLines);
        this.regionName = make('hud-small', dateLines);
        this.weatherCell = make('hud-cell hud-weather', when);
        this.temperature = make('hud-small', this.weatherCell);
        this.weatherIcon = null;
        this.sub = make('hud-box hud-sub');

        // Top right: supplies
        const supplies = make('hud-box hud-supplies');
        this.supplyValues = {};

        for (const [key, icon, label] of [['food', 'food', text.hudFood], ['water', 'water', text.hudWater],
            ['ammo', 'ammo', text.hudAmmo], ['stimpaks', 'meds', text.hudMeds], ['caps', 'caps', text.hudCaps]]) {
            const cell = make('hud-cell', supplies);
            cell.appendChild(hudIcon(icon));
            const lines = make('hud-lines', cell);
            make('hud-small', lines).textContent = label;
            this.supplyValues[key] = make('hud-value', lines);
        }

        // Under it: the next stop
        const next = make('hud-box hud-next');
        const nextCell = make('hud-cell', next);
        const nextLines = make('hud-lines', nextCell);
        make('hud-small', nextLines).textContent = text.hudNext;
        this.nextName = make('hud-big', nextLines);
        this.nextMiles = make('hud-value', nextCell);

        this.hint = make('hud-hint');
        this.hint.textContent = text.travelingHint;
    }

    buildCards(make) {
        const badge = make('card card-badge hud-box', this.cards);
        const gear = document.createElement('canvas');
        gear.width = 32;
        gear.height = 32;
        drawFrame(gear.getContext('2d'), 'vault_gear', 32, 32, 0, 0, 0);
        badge.appendChild(gear);

        this.cardElements = crew.members.map((member, index) => {
            const card = make('card hud-box', this.cards);
            const portrait = document.createElement('canvas');
            portrait.width = 56;
            portrait.height = 56;
            portrait.className = 'portrait';
            card.appendChild(portrait);
            const info = make('card-info', card);
            const name = make('card-name', info);
            name.textContent = member.name;
            const bars = {};

            for (const kind of ['health', 'rads']) {
                const row = make('bar-row', info);
                row.title = kind === 'health' ? text.hudHealth : text.hudRads;
                row.appendChild(hudIcon(kind, ''));
                bars[kind] = make('bar-fill' + (kind === 'rads' ? ' rads' : ''), make('bar', row));
            }

            const condition = make('card-condition', info);
            return { card, portrait, name, bars, condition, index, drawn: null };
        });
    }

    updateHud(state) {
        if (this.camp) return;

        this.updateCards(state);

        if (this.stopped) return;

        const pace = rules.paces[state.pace].name;
        const ration = rules.rations[state.rations].name;
        this.date.textContent = dateText(state.day);
        this.regionName.textContent = this.region === 'california' ? text.regionCalifornia : text.regionMojave;
        this.sub.textContent = `${pace} pace · ${ration} rations · ${fill(text.hudDay, { n: state.day })}`;

        for (const [key, element] of Object.entries(this.supplyValues)) {
            element.textContent = key === 'caps' ? `${state.caps}` : state[key];
        }

        this.nextName.textContent = landmarks[state.nextLandmark].name;
        this.shownMiles = null;
        this.shownNext = state.nextLandmark;
        this.updateMiles();
        this.updateWeather();
    }

    // Miles to the next stop, counting down one at a time as the wagon covers the day's miles
    updateMiles() {
        if (!this.nextMiles || !this.state) return;

        const moving = !this.camp && !this.stopped && this.dailyMiles !== undefined;
        const covered = moving ? Math.floor(this.dailyMiles * Math.min(this.dayProgress, 1)) : 0;
        const here = this.state.miles + covered;
        // Sights passed today give way to the stop after them
        let next = this.state.nextLandmark;
        while (isSight(next) && landmarks[next].mile <= here && covered > 0) ++next;
        const miles = Math.max(landmarks[next].mile - here, 0);

        if (next !== this.shownNext) {
            this.nextName.textContent = landmarks[next].name;
            this.shownNext = next;
        }

        if (miles !== this.shownMiles) {
            this.nextMiles.textContent = fill(text.hudMiles, { n: miles });
            this.shownMiles = miles;
        }
    }

    // The weather icon and temperature, which change through the day
    updateWeather() {
        if (!this.weatherCell) return;

        const up = this.dayProgress >= 0.08 && this.dayProgress < 0.76;
        const icon = this.weather || (up ? 'sun' : 'moon');
        const degrees = `${temperature(this.region, this.dayProgress, this.weather)}°F`;

        if (icon !== this.weatherIconName) {
            this.weatherIcon?.remove();
            this.weatherIcon = hudIcon(icon);
            this.weatherCell.prepend(this.weatherIcon);
            this.weatherIconName = icon;
        }

        if (degrees !== this.temperature.textContent) this.temperature.textContent = degrees;
    }

    updateCards(state) {
        for (const card of this.cardElements) {
            const member = state.crew[card.index];
            const frame = crew.portraitFrame(state, card.index);
            const key = portraitKey(frame, member);

            if (card.drawn !== key) {
                drawCrewPortrait(card.portrait.getContext('2d'), frame, member);
                card.drawn = key;
            }

            const conditions = member.alive ? crew.conditions(member) : [];
            card.card.classList.toggle('dead', !member.alive);
            card.bars.health.style.width = member.alive ? `${member.health}%` : '0%';
            card.bars.health.classList.toggle('low', member.health < rules.healthPoor);
            card.bars.rads.style.width = `${Math.min(member.rads / rules.radsFatal * 100, 100)}%`;
            card.condition.textContent = member.alive ? (conditions[0] || text.cardOk) : text.crewDead;
            card.condition.classList.toggle('warn', conditions.length > 0);
        }
    }

    // A framed message over the scene, like "Juno has come down with a fever."
    // The caravan pulls up and stands where it is (arriving somewhere), the sky held at
    // the time it got there
    arrive(place) {
        this.stopped = true;
        this.dailyMiles = 0;
        // Whoever's waiting by the road there, a little way ahead of the caravan
        this.greeters = (place?.greeters || []).map((who, index) => ({ who, x: 348 + index * 26, time: -0.3 * index }));
        if (this.hint) this.hint.hidden = true;
        if (this.nextName && place) {
            this.nextName.textContent = place.name;
            this.nextMiles.textContent = fill(text.hudMiles, { n: 0 });
        }
    }

    // "Location discovered", the way New Vegas announces a place: its map icon, its name,
    // sliding in at the top left, then fading
    discover(name, note = text.discovered, small = false) {
        this.hud.querySelector('.discovery')?.remove();
        const box = document.createElement('div');
        box.className = 'discovery' + (small ? ' small' : '');
        const glyph = document.createElement('canvas');
        glyph.width = 64;
        glyph.height = 64;
        drawGlyph(glyph, name, '#ffb642');
        const words = document.createElement('div');
        words.className = 'discovery-words';
        words.innerHTML = `<div class="discovery-name"></div><div class="discovery-note">${escapeHtml(note)}</div>`;
        words.firstChild.textContent = name;
        box.append(glyph, words);
        this.hud.appendChild(box);
    }

    showBanner(message, icon) {
        if (!message) return;

        // One at a time: a banner that comes up while another is showing waits its turn
        if (this.bannerTime > 0.6) {
            this.bannerQueue.push([message, icon]);
            return;
        }

        this.banner.innerHTML = '';

        if (icon && icon in BANNER_ICONS) {
            const iconCanvas = document.createElement('canvas');
            iconCanvas.width = 32;
            iconCanvas.height = 32;
            iconCanvas.className = 'banner-icon';
            drawFrame(iconCanvas.getContext('2d'), 'banner_icons_hd', 32, 32, BANNER_ICONS[icon], 0, 0);
            this.banner.appendChild(iconCanvas);
        }

        const words = document.createElement('span');
        words.textContent = message;
        this.banner.appendChild(words);
        this.banner.hidden = false;
        this.banner.classList.remove('show');
        void this.banner.offsetWidth;
        this.banner.classList.add('show');
        this.bannerTime = 3;
    }

    say(member, line) {
        const x = this.crewX(member);
        this.bubble.textContent = line;
        this.bubble.style.left = u(x);
        this.bubble.hidden = false;
        this.bubbleTime = 2;
    }

    crewX(member) {
        return this.camp ? CAMP_CREW_X[member] : CREW_X[member];
    }

    // ---- Each day -----------------------------------------------------------------------

    newDay(state) {
        this.state = state;
        this.dayProgress = 0;
        // The day's weather is rolled with the journey (caravan.js); the scene just shows it
        // At camp only rain and radstorms show (it's night, by the fire)
        const weather = this.showWeather ? todaysWeather(state) : null;
        this.weather = this.camp && weather !== 'rain' && weather !== 'radstorm' ? null : weather;

        this.air = new Weather(this.weather, { wet: !this.camp && this.showWeather && groundWet(state), camp: this.camp });
        this.air.listen();
        // Storms bring more cloud
        this.clouds = this.clouds.slice(0, CLOUD_STARTS.length);
        if (this.air.stormy) {
            this.clouds.push(...CLOUD_STARTS.slice(0, 3).map(([x, y, shape, speed]) => ({ x: x + 70, y: y - 6, shape: (shape + 1) % 3, speed: speed * 1.4 })));
        }

        this.region = state.miles >= rules.vegasMile ? 'vegas' : state.miles >= rules.mojaveMile ? 'mojave' : 'california';
        // Past Baker, the California scenery gives way to the open highway
        this.scenery = this.region === 'california' && state.miles >= rules.highwayMile ? 'highway' : this.region;
        this.far = 'bg_far_' + this.scenery;
        this.mid = 'bg_mid_' + this.scenery;
        this.near = this.scenery === 'vegas' ? 'bg_near_mojave' : 'bg_near_' + this.scenery;
        this.landmark = landmarks[state.nextLandmark];
        this.milesLeft = milesToNextLandmark(state);
        this.dailyMiles = dayPace(state);

        // What each crew member might say today, going by how they're doing
        this.lines = state.crew.map((member) => {
            if (!member.alive) return null;
            if (member.sick) return crewData.say.sick;
            if (member.dehydrated) return crewData.say.thirsty;
            if (member.rads >= rules.radsMild) return crewData.say.radSick;
            if (member.injured) return crewData.say.injured;
            if (member.addicted) return crewData.say.addicted;
            if (state.food === 0) return crewData.say.hungry;
            if (member.health < rules.healthPoor) return crewData.say.weak;
            return crewData.say.fine;
        });

        this.updateHud(state);
    }

    // ---- Every frame ----------------------------------------------------------------------

    update(seconds, dayProgress) {
        this.time += seconds;
        this.dayProgress = dayProgress;

        if (!this.camp && !this.stopped) {
            this.updateWeather();
            this.updateMiles();
            this.updateTumbleweed(seconds);
            this.updateDustDevil(seconds);
            this.updatePassersby(seconds);
        }

        if (!this.camp && !this.stopped) {
            // (wrapping at a multiple of every layer's width, so wider layers repeat less often)
            for (const layer of Object.keys(SPEEDS)) scroll[layer] = (scroll[layer] + SPEEDS[layer] * seconds) % (BG_WIDTH * 4);

            // Now and then something passes close in front
            this.framingWait -= seconds;

            if (this.framingWait <= 0) {
                this.framingWait = randRange(50, 110) / 10;
                this.framing.push({ frame: pick(FRAMING[this.region]), x: WIDTH + 4 });
            }

            for (const shape of this.framing) shape.x -= FRAMING_SPEED * seconds;
            this.framing = this.framing.filter((shape) => shape.x > -FRAMING_WIDTH * FRAMING_SCALE);
        }

        for (const cloud of this.clouds) {
            cloud.x -= cloud.speed * seconds * (this.camp ? 0.5 : 1);
            if (cloud.x < -CLOUD_WIDTH) cloud.x = WIDTH + randRange(10, 60);
        }

        // Smoke curling up from the campfire
        if (this.camp) {
            this.smokeWait -= seconds;

            if (this.smokeWait <= 0) {
                this.smokeWait = 0.18;
                this.smoke.push({ x: FIRE_LIGHT.x + randRange(-2, 2), y: FIRE_LIGHT.y - 16, age: 0, drift: randRange(3, 8) });
            }

            for (const puff of this.smoke) {
                puff.age += seconds;
                puff.y -= 11 * seconds;
                puff.x += (puff.drift + Math.sin(puff.age * 2 + puff.drift) * 4) * seconds;
            }

            this.smoke = this.smoke.filter((puff) => puff.age < 5);
        }

        this.air.update(seconds, !this.camp && !this.stopped);

        for (const spark of this.sparks) {
            spark.y -= 18 * seconds;
            if (spark.y < CAMP_FIRE.y - 40) spark.y = CAMP_FIRE.y + 8;
        }

        if (this.bannerTime > 0) {
            this.bannerTime -= seconds;
            if (this.bannerTime <= 0) this.banner.hidden = true;
        } else if (this.bannerQueue.length) {
            this.showBanner(...this.bannerQueue.shift());
        }

        if (this.bubbleTime > 0) {
            this.bubbleTime -= seconds;
            if (this.bubbleTime <= 0) this.bubble.hidden = true;
        } else if (!this.stopped && !this.quiet) {
            this.bubbleWait -= seconds;

            if (this.bubbleWait <= 0) {
                this.bubbleWait = randRange(25, 55) / 10;
                this.chatter();
            }
        }
    }

    // People with problems speak up more; healthy people chat now and then
    chatter() {
        const living = [];
        const troubled = [];

        this.lines.forEach((lines, member) => {
            if (!lines) return;
            living.push(member);
            if (lines !== crewData.say.fine) troubled.push(member);
        });

        let member = -1;

        if (troubled.length && rand(100) < 75) {
            member = pick(troubled);
        } else if (living.length && rand(100) < 50) {
            member = pick(living);
        }

        if (member < 0) return;

        // Someone who's fine mostly talks about the weather, if there is any
        const weather = crewData.sayWeather[this.weather || (this.air.puddles.length ? 'wet' : '')];
        const fine = this.lines[member] === crewData.say.fine;
        this.say(member, pick(fine && weather && rand(100) < 70 ? weather : this.lines[member]));
    }

    // Where the sun (or moon) is, going by the time of day
    sunPosition(percent) {
        const sunrise = 8;
        const sunset = 76;
        const day = !this.camp && percent >= sunrise && percent < sunset;
        const progress = day ? (percent - sunrise) / (sunset - sunrise) :
            (((this.camp ? 60 : percent) + 100 - sunset) % 100) / (100 - sunset + sunrise);
        return { day, x: 16 + progress * (WIDTH - 32), y: 82 - Math.sin(progress * Math.PI) * 62 };
    }

    render() {
        const context = this.context;
        const frame = Math.floor(this.time * 60);
        const percent = this.camp ? 92 : this.dayProgress * 100;
        const light = this.camp ? CAMP : lightAt(percent, this.weather);
        const sun = this.sunPosition(percent);
        this.sun = sun;
        const flicker = 0.85 + 0.1 * Math.sin(this.time * 13) + 0.05 * Math.sin(this.time * 31);

        // The sky: a gradient from overhead down to the horizon
        const sky = context.createLinearGradient(0, 0, 0, 124);
        sky.addColorStop(0, rgba(light.skyTop, 1));
        sky.addColorStop(1, rgba(light.skyBottom, 1));
        context.fillStyle = sky;
        context.fillRect(0, 0, WIDTH, HEIGHT);

        if (light.stars > 0.05 && this.weather !== 'dust' && !this.air.stormy) {
            this.drawMilkyWay(context, light.stars);
            context.globalAlpha = light.stars;
            STARS.forEach(([x, y], index) => drawFrame(context, 'star', 8, 8, (Math.floor(frame / (12 + (index % 5) * 3)) + index) % 2, x, y));
            context.globalAlpha = 1;
        }

        this.drawGlow(context, sun, light, 1);
        // Through storm clouds the sun or moon is only a pale smudge
        context.globalAlpha = this.air.stormy ? 0.2 : 1;
        drawFrameHD(context, 'sun_moon_hd', 32, 32, sun.day ? 0 : 1, sun.x - 8, sun.y - 8);
        context.globalAlpha = 1;
        this.air.drawRainbow(context, sun, this.dayProgress);
        this.drawClouds(light, sun);
        this.air.drawOvercast(context);

        if (sun.day && !this.camp) this.drawBirds(context, light);

        // Land, from far to near. Farther layers fade into the haze.
        this.drawGraded((layer) => this.drawLayer(layer, 'bg_ridge', scroll.ridge), 1, light, 1, 0, 60, 126);
        this.drawGraded((layer) => this.drawLayer(layer, this.far, scroll.far), 0.72, light, 1, 0, 36, 126);
        this.air.drawFar(context, light, scroll.far);

        const approach = this.approach();

        if (approach) {
            this.drawGraded((layer) => this.drawApproach(layer, approach, SKYLINE, 'vegas_skyline'), approach.depth, light);
            this.drawCityLights(context, approach, SKYLINE, 'vegas_skyline_lights', light);
        }

        this.drawMist(context, light);
        this.drawGlow(context, sun, light, 0.35);
        this.landmarkLights = [];
        this.drawGraded((layer) => {
            this.drawLayer(layer, this.mid, scroll.mid);
            this.drawLandmark(layer);
            if (approach) this.drawApproach(layer, approach, WELCOME, 'welcome_sign');
        }, 0.38, light, 1, 0, 0, 140);

        if (approach) this.drawCityLights(context, approach, WELCOME, 'welcome_sign_lights', light);
        this.drawDustDevil(context, light);

        for (const lamp of this.landmarkLights) {
            const glow = Math.min(light.dark * 1.3 + light.stars * 0.3, 1);

            if (glow > 0.05 && images[lamp.name]?.complete) {
                context.globalCompositeOperation = 'lighter';
                context.globalAlpha = glow;
                context.imageSmoothingEnabled = true;
                context.drawImage(images[lamp.name], lamp.x, lamp.y, lamp.width, lamp.height);
                context.imageSmoothingEnabled = false;
                context.globalAlpha = 1;
                context.globalCompositeOperation = 'source-over';
            }
        }
        this.rims = [];
        this.drawGraded((layer) => {
            this.drawLayer(layer, this.near, scroll.near);
            this.air.drawGround(layer, light, scroll.near);
            this.drawCaravan(layer, frame);
            this.drawTumbleweed(layer);
        }, 0, light, flicker, 0, CARAVAN_TOP, HEIGHT);
        if (this.camp) this.drawFire(context, frame, flicker);
        this.drawRims(context, light);
        this.drawLanterns(context, light);
        this.drawGraded((layer) => this.drawLayer(layer, 'bg_front', scroll.front), 0, light, flicker, 0.18, 160, HEIGHT);

        if (this.framing.length) this.drawGraded((layer) => this.drawFraming(layer), 0, light, flicker, 0.6);

        this.drawRays(context, sun, light);

        if (this.weather === 'heat') this.drawShimmer(context);
        this.air.drawAir(context, light);

        this.drawVignette(context);

        if (this.logo && images.logo.complete) {
            context.drawImage(images.logo, Math.round((WIDTH - 192) / 2), 6);
        }
    }

    // Draws one layer of land, then darkens, tints, and hazes it for the time of
    // day. depth: 0 is right here, 1 is the far horizon. At camp the fire lights
    // the near layers. extraDark deepens the foreground into a silhouette.
    // top and bottom: the band of the picture the layer can draw in, so only that much is
    // cleared, tinted and copied across (a phone feels every full-screen pass)
    drawGraded(draw, depth, light, flicker = 1, extraDark = 0, top = 0, bottom = HEIGHT) {
        const nearness = 1 - depth;
        // (the road and the caravan never go all the way dark: there's always a little
        // moonlight or lantern light to see them by, even in a storm)
        const dark = Math.min(light.dark * (0.55 + 0.45 * nearness) + extraDark * (0.4 + light.dark), depth === 0 && !extraDark ? 0.76 : 0.92);
        const haze = depth * light.hazeAmount + (light.extraHaze || 0) * (0.4 + depth);
        const firelit = this.camp && depth < 0.5;
        const lit = firelit ? light.lightAmount * 0.6 : light.lightAmount * (0.55 + 0.45 * nearness);

        // In plain daylight there's nothing to tint: straight onto the picture
        if (!firelit && dark <= 0.01 && lit <= 0.01 && haze <= 0.01) {
            draw(this.context);
            return;
        }

        const layer = this.layerContext;
        const height = bottom - top;
        layer.globalCompositeOperation = 'source-over';
        layer.clearRect(0, top, WIDTH, height);
        draw(layer);
        layer.globalCompositeOperation = 'source-atop';

        if (firelit) {
            // Firelight: dark far from the fire, warm close to it
            const shade = layer.createRadialGradient(FIRE_LIGHT.x, FIRE_LIGHT.y, 6, FIRE_LIGHT.x, FIRE_LIGHT.y, 130);
            shade.addColorStop(0, rgba(NIGHT_SHADE, 0.05));
            shade.addColorStop(0.35, rgba(NIGHT_SHADE, dark * 0.6));
            shade.addColorStop(1, rgba(NIGHT_SHADE, dark));
            layer.fillStyle = shade;
            layer.fillRect(0, top, WIDTH, height);
            layer.fillStyle = rgba(light.light, lit);
            layer.fillRect(0, top, WIDTH, height);

            const warm = layer.createRadialGradient(FIRE_LIGHT.x, FIRE_LIGHT.y, 4, FIRE_LIGHT.x, FIRE_LIGHT.y, 90 * flicker);
            warm.addColorStop(0, rgba([255, 150, 70], 0.6 * flicker));
            warm.addColorStop(1, rgba([255, 120, 60], 0));
            layer.fillStyle = warm;
            layer.fillRect(0, top, WIDTH, height);

            if (haze > 0.01) {
                layer.fillStyle = rgba(light.haze, haze);
                layer.fillRect(0, top, WIDTH, height);
            }
        } else {
            // The night's shade, then the light's color, then the haze, laid over one another:
            // worked out as the one color and strength that comes to the same thing
            let color = [0, 0, 0];
            let alpha = 0;

            for (const [tint, amount] of [[NIGHT_SHADE, dark], [light.light, lit], [light.haze, haze]]) {
                if (amount <= 0.01) continue;
                const over = alpha + amount * (1 - alpha);
                color = color.map((value, index) => (value * alpha * (1 - amount) + tint[index] * amount) / over);
                alpha = over;
            }

            layer.fillStyle = rgba(color, alpha);
            layer.fillRect(0, top, WIDTH, height);
        }

        layer.globalCompositeOperation = 'source-over';
        this.context.drawImage(this.layer, 0, top * SCALE, WIDTH * SCALE, height * SCALE, 0, top, WIDTH, height);
    }

    drawFraming(context) {
        const image = images.framing;

        if (!image || !image.complete) return;

        for (const shape of this.framing) {
            const width = FRAMING_WIDTH * FRAMING_SCALE;
            const height = FRAMING_HEIGHT * FRAMING_SCALE;
            const y = HEIGHT + FRAMING_SINK[shape.frame] - height;
            context.drawImage(image, 0, shape.frame * FRAMING_HEIGHT, FRAMING_WIDTH, FRAMING_HEIGHT,
                Math.round(shape.x), y, width, height);
        }
    }

    // Heat haze: the air over the horizon wavers, strip by strip
    drawShimmer(context) {
        const top = 96;
        const bottom = 150;

        // Copy the band once, then shift strips of the copy (drawing the canvas onto itself
        // strip by strip is slow on phones)
        if (!this.shimmerCanvas) {
            this.shimmerCanvas = document.createElement('canvas');
            this.shimmerCanvas.width = WIDTH * SCALE;
            this.shimmerCanvas.height = (bottom - top) * SCALE;
        }
        const band = this.shimmerCanvas;
        const bandContext = band.getContext('2d');
        bandContext.clearRect(0, 0, band.width, band.height);
        bandContext.drawImage(this.canvas, 0, top * SCALE, band.width, band.height, 0, 0, band.width, band.height);

        context.save();
        context.setTransform(1, 0, 0, 1, 0, 0);
        for (let y = top; y < bottom; y += 2) {
            const strength = 1 - Math.abs(y - 122) / 30;
            const offset = Math.sin(this.time * 7 + y * 0.6) * strength * 1.2 * SCALE;
            if (Math.abs(offset) < 0.5) continue;
            context.drawImage(band, 0, (y - top) * SCALE, WIDTH * SCALE, 2 * SCALE, offset, y * SCALE, WIDTH * SCALE, 2 * SCALE);
        }
        context.restore();
    }

    // Darkened edges, like an old lens, which also help the HUD text stand out
    // Darker edges all round, drawn once and reused, since it never changes
    // Far from any city lights, the Milky Way: a faint band of haze and tiny stars across
    // the sky, with a darker lane of dust down its middle. Made once, then faded in at night.
    // Now and then a shooting star.
    drawMilkyWay(context, amount) {
        if (!milkyWay) {
            const band = document.createElement('canvas');
            band.width = WIDTH * SCALE;
            band.height = 124 * SCALE;
            const c = band.getContext('2d');
            c.scale(SCALE, SCALE);
            // The band runs from low on the left up to the top right
            const along = (x) => 104 - x * 0.24;
            for (let x = 0; x < WIDTH; x += 2) {
                const y = along(x);
                const glow = c.createLinearGradient(0, y - 22, 0, y + 22);
                glow.addColorStop(0, 'rgba(200, 200, 255, 0)');
                glow.addColorStop(0.5, 'rgba(210, 205, 250, 0.16)');
                glow.addColorStop(1, 'rgba(200, 200, 255, 0)');
                c.fillStyle = glow;
                c.fillRect(x, y - 22, 2, 44);
            }
            let seed = 11;
            const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
            for (let i = 0; i < 700; ++i) {
                const x = random() * WIDTH;
                const spread = (random() + random() + random() - 1.5) * 26;
                const bright = random();
                c.fillStyle = `rgba(235, 235, 255, ${0.15 + bright * 0.45})`;
                c.fillRect(x, along(x) + spread, 0.5, 0.5);
            }
            // The dark lane
            c.globalCompositeOperation = 'destination-out';
            for (let x = 0; x < WIDTH; x += 1) {
                const y = along(x) + Math.sin(x * 0.05) * 3;
                c.fillStyle = 'rgba(0, 0, 0, 0.45)';
                c.fillRect(x, y - 1.5 + Math.sin(x * 0.13) * 1.5, 1, 2.5);
            }
            milkyWay = band;
        }

        context.globalAlpha = Math.min(amount, 1) * 0.9;
        context.drawImage(milkyWay, 0, 0, WIDTH, 124);
        context.globalAlpha = 1;

        // A shooting star, once in a while
        if (!this.meteor && Math.random() < 0.0025 * amount) {
            this.meteor = { x: 60 + Math.random() * 300, y: 6 + Math.random() * 30, time: 0 };
        }
        if (this.meteor) {
            const meteor = this.meteor;
            meteor.time += 1 / 60;
            const t = meteor.time / 0.6;
            if (t >= 1) {
                this.meteor = null;
            } else {
                const x = meteor.x + t * 60;
                const y = meteor.y + t * 22;
                const tail = context.createLinearGradient(x - 18, y - 6.6, x, y);
                tail.addColorStop(0, 'rgba(255, 255, 255, 0)');
                tail.addColorStop(1, `rgba(255, 255, 240, ${(1 - t) * amount})`);
                context.strokeStyle = tail;
                context.lineWidth = 0.75;
                context.beginPath();
                context.moveTo(x - 18, y - 6.6);
                context.lineTo(x, y);
                context.stroke();
            }
        }
    }

    // Now and then a tumbleweed comes bouncing down the road, faster than the wagon
    updateTumbleweed(seconds) {
        if (this.logo || this.weather === 'rain' || this.weather === 'radstorm') return;

        if (!this.tumbleweed) {
            this.tumbleWait = (this.tumbleWait ?? randRange(40, 120) / 10) - seconds;
            if (this.tumbleWait > 0) return;
            this.tumbleWait = randRange(90, 260) / 10;
            this.tumbleweed = { x: WIDTH + 12, y: randRange(150, 163), speed: randRange(90, 130), time: 0, size: randRange(6, 9) };
        }

        const weed = this.tumbleweed;
        weed.time += seconds;
        weed.x -= weed.speed * seconds * (this.weather === 'dust' ? 1.5 : 1);
        if (weed.x < -16) this.tumbleweed = null;
    }

    drawTumbleweed(context) {
        const weed = this.tumbleweed;
        if (!weed) return;

        // Bounces that get lower, then a fresh hop
        const hop = Math.abs(Math.sin(weed.time * 5.5)) * (4 + 3 * Math.abs(Math.sin(weed.time * 0.9)));
        const cx = weed.x;
        const cy = weed.y - weed.size - hop;
        const spin = -weed.time * 9;

        context.fillStyle = `rgba(40, 28, 24, ${0.28 - hop * 0.02})`;
        context.beginPath();
        context.ellipse(cx, weed.y, weed.size * 0.9, 1.2, 0, 0, Math.PI * 2);
        context.fill();

        // A tangle of twigs: a dark, see-through heart, then loops at different angles,
        // turning as it rolls, lit on top
        context.fillStyle = 'rgba(92, 64, 42, 0.55)';
        context.beginPath();
        context.arc(cx, cy, weed.size * 0.8, 0, Math.PI * 2);
        context.fill();
        context.lineWidth = 0.5;
        for (let loop = 0; loop < 9; ++loop) {
            context.strokeStyle = ['rgb(112, 80, 52)', 'rgb(150, 112, 72)', 'rgb(186, 146, 96)'][loop % 3];
            context.beginPath();
            context.ellipse(cx + Math.sin(loop * 2.1) * 0.8, cy + Math.cos(loop * 1.3) * 0.6, weed.size * (0.75 + 0.05 * (loop % 4)),
                weed.size * (0.3 + 0.08 * loop), spin + loop * 0.7, 0, Math.PI * 2);
            context.stroke();
        }
        context.fillStyle = 'rgba(214, 176, 120, 0.8)';
        for (let twig = 0; twig < 5; ++twig) {
            const angle = spin * 0.5 + twig * 1.26;
            context.fillRect(cx + Math.cos(angle) * weed.size * 0.9, cy + Math.sin(angle) * weed.size * 0.9 - 0.5, 1, 0.5);
        }
    }

    // Out in the Mojave on a hot, still day, a dust devil wanders across the flats
    updateDustDevil(seconds) {
        const hot = this.weather === 'heat' || !this.weather;
        if (this.logo || this.region === 'california' || !hot) return;

        if (!this.devil) {
            this.devilWait = (this.devilWait ?? randRange(20, 90) / 10) - seconds;
            if (this.devilWait > 0 || this.dayProgress < 0.25 || this.dayProgress > 0.7) return;
            this.devilWait = randRange(200, 420) / 10;
            this.devil = { x: randRange(240, 420), time: 0, life: randRange(90, 140) / 10, height: randRange(34, 50) };
        }

        this.devil.time += seconds;
        this.devil.x -= (SPEEDS.mid * 0.8 + 4) * seconds;
        if (this.devil.time > this.devil.life || this.devil.x < -20) this.devil = null;
    }

    drawDustDevil(context, light) {
        const devil = this.devil;
        if (!devil || light.dark > 0.4) return;

        const fade = Math.min(devil.time / 1.5, (devil.life - devil.time) / 1.5, 1);
        const base = 134;
        // A funnel of dust: narrow and dense at the ground, wide and thin above, leaning
        // and wobbling as it turns
        for (let i = 0; i < 26; ++i) {
            const up = i / 25;
            const y = base - up * devil.height;
            const width = 1.5 + up * up * 9;
            const sway = Math.sin(devil.time * 2 + up * 3) * 2.5 * up + up * 5;
            const turn = Math.sin(devil.time * 9 + i * 1.7) * width * 0.6;
            context.fillStyle = `rgba(236, 214, 178, ${(0.5 - up * 0.28) * fade})`;
            context.beginPath();
            context.ellipse(devil.x + sway + turn * 0.3, y, width, 1.6, 0, 0, Math.PI * 2);
            context.fill();
            // Darker streaks of grit whipping round it
            context.fillStyle = `rgba(150, 118, 88, ${(0.45 - up * 0.3) * fade})`;
            context.fillRect(devil.x + sway + turn, y, 1, 0.5);
        }
        // Dust kicked up round its foot
        context.fillStyle = `rgba(206, 176, 134, ${0.3 * fade})`;
        context.beginPath();
        context.ellipse(devil.x, base + 1, 8, 2, 0, 0, Math.PI * 2);
        context.fill();
    }

    drawVignette(context) {
        if (!vignette) {
            vignette = document.createElement('canvas');
            vignette.width = WIDTH * SCALE;
            vignette.height = HEIGHT * SCALE;
            const v = vignette.getContext('2d');
            v.setTransform(SCALE, 0, 0, SCALE, 0, 0);

            const top = v.createLinearGradient(0, 0, 0, 40);
            top.addColorStop(0, 'rgba(0,0,0,0.38)');
            top.addColorStop(1, 'rgba(0,0,0,0)');
            v.fillStyle = top;
            v.fillRect(0, 0, WIDTH, 40);

            const bottom = v.createLinearGradient(0, 150, 0, HEIGHT);
            bottom.addColorStop(0, 'rgba(0,0,0,0)');
            bottom.addColorStop(1, 'rgba(0,0,0,0.4)');
            v.fillStyle = bottom;
            v.fillRect(0, 150, WIDTH, HEIGHT - 150);

            for (const [from, to] of [[0, 36], [WIDTH, WIDTH - 36]]) {
                const side = v.createLinearGradient(from, 0, to, 0);
                side.addColorStop(0, 'rgba(0,0,0,0.25)');
                side.addColorStop(1, 'rgba(0,0,0,0)');
                v.fillStyle = side;
                v.fillRect(Math.min(from, to), 0, 36, HEIGHT);
            }
        }

        context.drawImage(vignette, 0, 0, WIDTH, HEIGHT);
    }

    // A soft halo of light around the sun or moon, added on top
    drawGlow(context, sun, light, amount) {
        const strength = light.glow * amount;

        if (strength < 0.01) return;

        const radius = 60 + light.glow * 70;
        const color = sun.day ? [255, 226, 170] : [150, 170, 255];
        const glow = context.createRadialGradient(sun.x, sun.y, 0, sun.x, sun.y, radius);
        glow.addColorStop(0, rgba(color, strength * 0.9));
        glow.addColorStop(0.2, rgba(color, strength * 0.35));
        glow.addColorStop(1, rgba(color, 0));
        context.globalCompositeOperation = 'lighter';
        context.fillStyle = glow;
        context.fillRect(sun.x - radius, sun.y - radius, radius * 2, radius * 2);
        context.globalCompositeOperation = 'source-over';
    }

    // Clouds, colored by the sky around them, then lit: bright along their tops at midday,
    // gold down the side facing a low sun, a thin cold edge under the moon
    drawClouds(light, sun) {
        if (!images.clouds_hd || !images.clouds_hd.complete) return;

        const layer = this.layerContext;
        layer.globalCompositeOperation = 'source-over';
        layer.clearRect(0, 0, WIDTH, CLOUD_BOTTOM);

        for (const cloud of this.clouds) drawFrameHD(layer, 'clouds_hd', CLOUD_WIDTH * 2, CLOUD_HEIGHT * 2, cloud.shape, cloud.x, cloud.y);

        // Their shaded undersides take the color of the sky near the horizon
        layer.globalCompositeOperation = 'source-atop';
        layer.fillStyle = rgba(NIGHT_SHADE, light.dark * 0.92);
        layer.fillRect(0, 0, WIDTH, CLOUD_BOTTOM);
        layer.fillStyle = rgba(light.skyBottom, 0.22);
        layer.fillRect(0, 0, WIDTH, CLOUD_BOTTOM);
        layer.fillStyle = rgba(light.light, light.lightAmount * 0.7);
        layer.fillRect(0, 0, WIDTH, CLOUD_BOTTOM);

        if (!this.air.stormy) {
            const low = sun.day ? Math.min(light.rays, 1) : 0;                 // how low and golden the sun is
            const overhead = sun.day ? 0.5 * (1 - light.dark) * (1 - low * 0.7) : 0.3 * light.stars;
            layer.globalCompositeOperation = 'lighter';

            for (const cloud of this.clouds) {
                layer.globalAlpha = overhead;
                drawFrameHD(layer, 'clouds_hd_top', CLOUD_WIDTH * 2, CLOUD_HEIGHT * 2, cloud.shape, cloud.x, cloud.y);

                if (low > 0.05) {
                    // (a cloud right in front of the sun glows a little less down its side)
                    const side = sun.x < cloud.x + CLOUD_WIDTH / 2 ? 'l' : 'r';
                    layer.globalAlpha = Math.min(low * (1 - light.dark * 0.4), 1);
                    drawFrameHD(layer, `clouds_hd_glow_${side}`, CLOUD_WIDTH * 2, CLOUD_HEIGHT * 2, cloud.shape, cloud.x, cloud.y);
                }
            }
            layer.globalAlpha = 1;
        }
        layer.globalCompositeOperation = 'source-over';

        this.context.globalAlpha = this.weather === 'dust' ? 0.5 : 0.95;
        this.context.drawImage(this.layer, 0, 0, WIDTH * SCALE, CLOUD_BOTTOM * SCALE, 0, 0, WIDTH, CLOUD_BOTTOM);
        this.context.globalAlpha = 1;
    }

    // A band of mist lying along the foot of the far hills
    drawMist(context, light) {
        const amount = light.mist + (light.extraHaze || 0);

        if (amount < 0.02) return;

        const mist = context.createLinearGradient(0, 88, 0, 128);
        mist.addColorStop(0, rgba(light.haze, 0));
        mist.addColorStop(0.7, rgba(light.haze, amount * 0.75));
        mist.addColorStop(1, rgba(light.haze, amount * 0.5));
        context.fillStyle = mist;
        context.fillRect(0, 88, WIDTH, 40);
    }

    // Shafts of light slanting down from a low sun
    drawRays(context, sun, light) {
        if (!sun.day || light.rays < 0.05) return;

        context.globalCompositeOperation = 'lighter';

        for (let index = 0; index < 5; ++index) {
            const angle = Math.PI / 2 + (sun.x < WIDTH / 2 ? -1 : 1) * (0.25 + index * 0.22) + Math.sin(this.time * 0.3 + index) * 0.03;
            const spread = 0.035 + (index % 2) * 0.02;
            const length = 320;
            context.fillStyle = rgba([255, 214, 150], light.rays * (0.05 + (index % 3) * 0.015));
            context.beginPath();
            context.moveTo(sun.x, sun.y);
            context.lineTo(sun.x + Math.cos(angle - spread) * length, sun.y + Math.sin(angle - spread) * length);
            context.lineTo(sun.x + Math.cos(angle + spread) * length, sun.y + Math.sin(angle + spread) * length);
            context.closePath();
            context.fill();
        }

        context.globalCompositeOperation = 'source-over';
    }

    // Birds: a pair of vultures wheeling far off, and now and then a flock crossing the sky
    drawBirds(context, light) {
        context.fillStyle = rgba([40, 30, 40], 0.75 - light.dark * 0.5);

        // One bird, wings up (0), level (1) or down (2); `size` is the width of one of its dots
        const bird = (x, y, wings, size) => {
            const lift = [[-2, -1, 0, 0, 0, -1, -2], [-1, 0, 0, 0, 0, 0, -1], [1, 1, 0, 0, 0, 1, 1]][wings];
            x = Math.round(x * 2) / 2;
            y = Math.round(y * 2) / 2;
            for (let dot = 0; dot < 7; ++dot) context.fillRect(x + (dot - 3) * size, y + lift[dot] * size, size, size);
            context.fillRect(x, y + size, size, size);                          // the body, hanging under the wings
        };

        // Vultures soar on the turn, and only now and then beat their wings
        for (const [cx, cy, radius, speed] of BIRDS) {
            const angle = this.time * speed;
            const beat = (this.time * 0.9 + cx) % 6;
            bird(cx + Math.cos(angle) * radius, cy + Math.sin(angle) * radius * 0.35, beat < 0.25 ? 0 : beat < 0.5 ? 2 : 1, 1);
        }

        // A skein of small birds, crossing about once a minute, a little higher or lower each time
        const lap = this.time / FLOCK_LAP;
        const pass = Math.floor(lap);
        const x = WIDTH + 30 - (lap - pass) * FLOCK_LAP * FLOCK_SPEED;
        const y = 22 + ((pass * 37) % 5) * 6;

        if (x > -40) {
            for (let place = 0; place < 5; ++place) {
                const back = Math.ceil(place / 2);
                const side = place % 2 ? 1 : -1;
                const wings = Math.floor(this.time * 5 + place * 1.3) % 4;
                bird(x + back * 7, y + back * 3 * side + Math.sin(this.time * 1.7 + place) * 0.6, wings === 3 ? 1 : wings, 0.5);
            }
        }
    }

    // The campfire, its sparks, its smoke, and its glow
    // The campfire, its sparks, smoke and glow. Drawn after the crew, but anyone standing in
    // front of it (nearer the viewer than its stones) is cut out of it, so they stand before
    // the flames, dark against them, with the firelight on their edges.
    drawFire(context, frame, flicker) {
        const front = this.rims.filter((rim) => rim.name === 'crew_hd' && rim.y + CREW_FOOT > FIRE_GROUND + 1);

        // Someone just in front of the fire is backlit: their face side falls into shadow
        for (const rim of front) {
            const near = Math.abs(rim.x + rim.width / 4 - FIRE_LIGHT.x);
            if (near > 48) continue;
            rim.backlit = true;
            const dark = 0.5 * (1 - near / 48) + 0.2;
            this.drawTinted(context, rim, `rgba(10, 8, 20, ${dark.toFixed(3)})`);
        }

        if (!this.fireCanvas) this.fireCanvas = document.createElement('canvas');
        const layer = this.fireCanvas;
        if (layer.width !== context.canvas.width || layer.height !== context.canvas.height) {
            layer.width = context.canvas.width;
            layer.height = context.canvas.height;
        }
        const fire = layer.getContext('2d');
        const fireTop = FIRE_TOP * SCALE;          // nothing of the fire reaches higher than this
        const cutOut = () => {
            fire.globalCompositeOperation = 'destination-out';
            for (const rim of front) drawFrameHD(fire, rim.name, rim.width, rim.height, rim.frame, rim.x, rim.y, rim.flip);
            fire.globalCompositeOperation = 'source-over';
        };
        const begin = () => {
            fire.setTransform(1, 0, 0, 1, 0, 0);
            fire.clearRect(0, fireTop, layer.width, layer.height - fireTop);
            fire.setTransform(SCALE, 0, 0, SCALE, 0, 0);
            fire.imageSmoothingEnabled = false;
        };
        const put = (mode) => {
            context.save();
            context.setTransform(1, 0, 0, 1, 0, 0);
            context.globalCompositeOperation = mode;
            context.drawImage(layer, 0, fireTop, layer.width, layer.height - fireTop, 0, fireTop, layer.width, layer.height - fireTop);
            context.restore();
        };

        // The fire itself, its smoke and sparks
        begin();
        for (const puff of this.smoke) {
            const t = puff.age / 5;
            const size = 2 + t * 9;
            fire.fillStyle = rgba([112 + (1 - t) * 60, 104 + (1 - t) * 20, 120], 0.3 * (1 - t) * Math.min(puff.age * 3, 1));
            fire.beginPath();
            fire.arc(puff.x, puff.y, size, 0, Math.PI * 2);
            fire.fill();
        }
        drawFrameHD(fire, 'fire_hd', 64, 64, Math.floor(frame / 5) % 6, CAMP_FIRE.x, CAMP_FIRE.y);
        this.sparks.forEach((spark, index) => {
            const drift = ((Math.floor(frame / 8) + index * 3) % 7) - 3;
            drawFrame(fire, 'spark', 8, 8, (Math.floor(frame / 6) + index) % 2, CAMP_FIRE.x + 12 + drift, spark.y);
        });
        cutOut();
        put('source-over');

        // Its glow, which doesn't reach the fronts of those standing before it
        begin();
        const radius = 64 * flicker;
        const glow = fire.createRadialGradient(FIRE_LIGHT.x, FIRE_LIGHT.y, 0, FIRE_LIGHT.x, FIRE_LIGHT.y, radius);
        glow.addColorStop(0, rgba([255, 170, 80], 0.45 * flicker));
        glow.addColorStop(0.4, rgba([255, 120, 50], 0.12 * flicker));
        glow.addColorStop(1, rgba([255, 100, 40], 0));
        fire.fillStyle = glow;
        fire.fillRect(FIRE_LIGHT.x - radius, FIRE_LIGHT.y - radius, radius * 2, radius * 2);
        cutOut();
        put('lighter');
    }

    // A sprite drawn again in one flat color (for shading it after it's drawn)
    drawTinted(context, rim, color) {
        if (!images[rim.name]?.complete) return;
        if (!this.shadeCanvas) this.shadeCanvas = document.createElement('canvas');
        const off = this.shadeCanvas;
        if (off.width !== rim.width || off.height !== rim.height) {
            off.width = rim.width;
            off.height = rim.height;
        }
        const c = off.getContext('2d');
        c.globalCompositeOperation = 'source-over';
        c.clearRect(0, 0, rim.width, rim.height);
        c.imageSmoothingEnabled = false;
        c.drawImage(images[rim.name], 0, rim.frame * rim.height, rim.width, rim.height, 0, 0, rim.width, rim.height);
        c.globalCompositeOperation = 'source-in';
        c.fillStyle = color;
        c.fillRect(0, 0, rim.width, rim.height);
        drawFrameHD(context, off, rim.width, rim.height, 0, rim.x, rim.y, rim.flip);
    }

    drawLayer(context, name, offset) {
        const image = images[name];

        if (!image || !image.complete) return;

        const width = image.width;
        for (let x = -Math.round(offset % width); x < WIDTH; x += width) context.drawImage(image, x, 0);
    }

    // How far the caravan is from New Vegas on the final stretch, or null before it
    approach() {
        if (this.region !== 'vegas' || this.state.nextLandmark !== landmarks.length - 1) return null;

        const miles = Math.max(this.milesLeft - this.dailyMiles * this.dayProgress, 0);
        const total = landmarks[landmarks.length - 1].mile - rules.vegasMile;
        return { miles, depth: 0.5 + 0.25 * Math.min(miles / total, 1) };
    }

    placeOf(approach, piece) {
        return { x: piece.arrivalX + approach.miles * piece.pixelsPerMile, y: piece.y + approach.miles * piece.sinkPerMile };
    }

    drawApproach(context, approach, piece, name) {
        const { x, y } = this.placeOf(approach, piece);

        if (x > WIDTH || x + piece.width / 2 < 0) return;

        drawFrameHD(context, name, piece.width, piece.height, 0, x, y);
    }

    // Windows, neon, and bulbs that glow as the light goes
    drawCityLights(context, approach, piece, name, light) {
        const glow = Math.min(light.dark * 1.3 + light.stars * 0.3, 1);
        const { x, y } = this.placeOf(approach, piece);

        if (glow < 0.05 || x > WIDTH || x + piece.width / 2 < 0) return;

        context.globalCompositeOperation = 'lighter';
        context.globalAlpha = glow;
        drawFrameHD(context, name, piece.width, piece.height, 0, x, y);
        context.globalAlpha = 1;
        context.globalCompositeOperation = 'source-over';
    }

    // The stops ahead, growing on the horizon, and the ones passed, shrinking away behind.
    // Sights slide by without stopping; the farthest are drawn first.
    drawLandmark(context) {
        if (!this.landmark) return;

        const here = this.state.miles + (this.camp ? 0 : this.dailyMiles * this.dayProgress);
        const inView = [];
        let aheadCount = 0;
        let behind = null;

        // The next two stops ahead, and the last one behind, so a cluster of stops doesn't
        // crowd the horizon
        landmarks.forEach((place, index) => {
            const ahead = place.mile - here;

            // New Vegas has its own skyline
            if (this.region === 'vegas' && index === landmarks.length - 1) return;

            if (ahead >= 0 && ahead <= LANDMARK_RANGE && aheadCount < 2) {
                inView.push([place, ahead]);
                ++aheadCount;
            } else if (ahead < 0 && -ahead <= LANDMARK_BEHIND) {
                behind = [place, ahead];
            }
        });

        if (behind) inView.push(behind);

        inView.sort((first, second) => Math.abs(second[1]) - Math.abs(first[1]));

        for (const [place, ahead] of inView) this.drawOneLandmark(context, place, Math.abs(ahead), ahead >= 0 ? 1 : -1);
    }

    // side: 1 ahead of the caravan, -1 behind it
    drawOneLandmark(context, landmark, miles, side) {
        const art = landmark.art;
        const hd = LANDMARK_HD[art];
        const scale = 1 - miles / (LANDMARK_RANGE * 2);
        // On the title screen, the town sits right of the fire, clear of the menu
        const x = LANDMARK_ARRIVAL_X + side * miles * LANDMARK_PIXELS_PER_MILE + (this.logo ? 70 : 0);

        if (hd && images[hd.name]?.complete) {
            // Smoothed, since it's drawn smaller than the picture
            const width = hd.width / 2 * scale * hd.arrival;
            const height = hd.height / 2 * scale * hd.arrival;
            const place = { x: Math.round((x - width / 2) * 2) / 2, y: Math.round((LANDMARK_BASE_Y - height) * 2) / 2, width, height };
            context.imageSmoothingEnabled = true;
            context.drawImage(images[hd.name], place.x, place.y, width, height);
            context.imageSmoothingEnabled = false;
            if (hd.lights) this.landmarkLights.push({ name: hd.lights, ...place });
            return;
        }

        if (!images.landmarks.complete || (art + 1) * 128 > images.landmarks.height) return;

        const width = Math.round(64 * scale);
        const height = Math.round(128 * scale);
        context.drawImage(images.landmarks, 0, art * 128, 64, 128, Math.round(x - width / 2), LANDMARK_BASE_Y - height, width, height);
    }

    // A soft shadow on the ground, stretched away from the sun (or the fire)
    drawShadow(context, x, footY, halfWidth) {
        let direction = 0;
        let length = 2;
        let strength = 0.28;

        if (this.camp) {
            // Away from the fire: sideways, and toward the viewer for someone standing in front of it
            const dx = x - FIRE_LIGHT.x;
            const dy = (footY - FIRE_GROUND) * 4;
            const distance = Math.hypot(dx, dy) || 1;
            const reach = Math.min(distance / 5, 16);
            const ox = dx / distance * reach / 2;
            const oy = Math.max(dy, 0) / distance * reach * 0.3;
            context.fillStyle = 'rgba(20, 12, 14, 0.45)';
            context.beginPath();
            context.ellipse(x + ox, footY + oy, halfWidth + Math.abs(ox), 1.8 + oy * 0.8, 0, 0, Math.PI * 2);
            context.fill();
            return;
        } else if (this.sun) {
            direction = Math.sign(x - this.sun.x) || 1;
            const low = Math.min(Math.max((this.sun.y - 22) / 60, 0), 1);
            length = 3 + low * low * 26;
            strength = this.sun.day ? 0.26 + low * 0.08 : 0.14;
        }

        context.fillStyle = `rgba(28, 18, 20, ${strength})`;
        context.beginPath();
        context.ellipse(x + direction * length / 2, footY, halfWidth + length / 2, 1.8, 0, 0, Math.PI * 2);
        context.fill();
    }

    // A puff of dust at a point on the road: `age` of `life` frames, drifting back and up,
    // swelling and thinning out. Drawn as a few stacked pixel discs, so it stays crisp.
    drawPuff(context, x, y, age, life, strength) {
        const t = age / life;
        if (t >= 1) return;
        const cx = Math.round(x - t * 14);
        const cy = Math.round(y - t * 4);
        const r = 1.5 + t * 4;
        context.fillStyle = `rgba(206, 180, 140, ${strength * (1 - t)})`;
        for (let dy = -Math.ceil(r); dy <= Math.ceil(r); dy += 0.5) {
            const half = Math.sqrt(Math.max(r * r - dy * dy, 0)) * 1.4;
            if (half < 0.5) continue;
            context.fillRect(Math.round((cx - half) * 2) / 2, cy + dy, Math.round(half * 4) / 2, 0.5);
        }
    }

    // Lanterns glowing warm once the light starts to go: a soft halo and a bright core
    drawLanterns(context, light) {
        const glow = Math.min(light.dark * 1.5 + light.stars * 0.3, 1);
        if (glow < 0.08 || !this.lanterns) return;

        context.globalCompositeOperation = 'lighter';
        // Flames flicker: each lamp wavers a little, out of step with the others
        const flicker = (seed) => 0.88 + 0.08 * Math.sin(this.time * 9 + seed * 2.3) + 0.04 * Math.sin(this.time * 23 + seed);
        if (this.wagonGlow && images.wagon_glow?.complete) {
            context.globalAlpha = 0.32 * glow * flicker(7);
            drawFrameHD(context, 'wagon_glow', 144, 80, 0, this.wagonGlow.x, this.wagonGlow.y);
            context.globalAlpha = 1;
        }
        // The wagon's lantern throws a pool of warm light on the road under it
        if (!this.camp && this.lanterns[0]) {
            const lamp = this.lanterns[0];
            const groundY = WAGON.y + 39.5;
            context.save();
            context.translate(lamp.x, groundY);
            context.scale(1, 0.17);
            const pool = context.createRadialGradient(0, 0, 0, 0, 0, 52);
            pool.addColorStop(0, `rgba(255, 170, 90, ${0.26 * glow * flicker(3)})`);
            pool.addColorStop(0.5, `rgba(255, 140, 70, ${0.1 * glow * flicker(3)})`);
            pool.addColorStop(1, 'rgba(255, 130, 60, 0)');
            context.fillStyle = pool;
            context.fillRect(-52, -52, 104, 104);
            context.restore();
        }

        // Moths, drawn to the wagon's lantern once it's properly dark
        if (glow > 0.4 && this.lanterns[0]) {
            const lamp = this.lanterns[0];
            context.fillStyle = `rgba(255, 236, 200, ${0.7 * glow})`;
            for (let moth = 0; moth < 3; ++moth) {
                const t = this.time * (2.2 + moth * 0.7) + moth * 2.1;
                const mx = lamp.x + Math.sin(t) * (3 + moth) + Math.sin(t * 2.3) * 1.5;
                const my = lamp.y - 2 + Math.cos(t * 1.3) * (2 + moth * 0.8);
                context.fillRect(Math.round(mx * 2) / 2, Math.round(my * 2) / 2, 1, 0.5);
            }
        }

        this.lanterns.forEach((lamp, index) => {
            const f = flicker(index);
            const halo = context.createRadialGradient(lamp.x, lamp.y, 0, lamp.x, lamp.y, 16);
            halo.addColorStop(0, `rgba(255, 190, 110, ${0.42 * glow * f})`);
            halo.addColorStop(0.35, `rgba(255, 150, 70, ${0.16 * glow * f})`);
            halo.addColorStop(1, 'rgba(255, 140, 60, 0)');
            context.fillStyle = halo;
            context.fillRect(lamp.x - 16, lamp.y - 16, 32, 32);
            context.fillStyle = `rgba(255, 236, 170, ${0.9 * glow})`;
            context.fillRect(lamp.x - 0.5, lamp.y - 1, 1, 2);
        });
        context.globalCompositeOperation = 'source-over';
    }

    // Now and then, by day, travelers pass on the far side of the road going the other way:
    // an NCR patrol, a trader, a prospector, someone with a dog
    updatePassersby(seconds) {
        if (this.logo || !this.sun?.day || this.weather === 'radstorm') {
            this.passersby = null;
            return;
        }

        if (!this.passersby) {
            this.passerbyWait = (this.passerbyWait ?? randRange(60, 160) / 10) - seconds;
            if (this.passerbyWait > 0) return;
            this.passerbyWait = randRange(180, 420) / 10;
            const group = pick(PASSERSBY[this.scenery] || PASSERSBY[this.region]);
            // The dog goes first, a few steps ahead; people walk a little apart
            this.passersby = group.map((who, index) => ({ who, x: WIDTH + 8 + index * (who === 'dog' ? -14 : 20), time: index * 0.3 }));
        }

        for (const walker of this.passersby) {
            walker.time += seconds;
            walker.x -= (SPEEDS.near + PASSERBY_WALK * (walker.who === 'dog' ? 1.2 : 1)) * seconds;
        }
        if (this.passersby.every((walker) => walker.x < -48)) this.passersby = null;
    }

    drawPassersby(context) {
        if (!this.passersby) return;
        for (const walker of this.passersby) {
            const kind = EXTRA_KINDS.indexOf(walker.who);
            if (kind < 0 || walker.x > WIDTH || walker.x < -48) continue;
            const frame = kind * 4 + Math.floor(walker.time * 7) % 2;
            const bob = Math.floor(walker.time * 7) % 2 ? -0.5 : 0;
            this.drawShadow(context, walker.x + 12, PASSERBY_Y + 31, 4);
            this.drawLit(context, 'extras_hd', 48, 64, frame, walker.x, PASSERBY_Y - 1 + bob, true, 0.12);
        }
    }

    // Townsfolk by the road where the caravan has pulled in: they walk up the last few steps,
    // then stand facing the caravan
    drawGreeters(context) {
        if (!this.greeters) return;
        for (const greeter of this.greeters) {
            const kind = EXTRA_KINDS.indexOf(greeter.who);
            if (kind < 0) continue;
            greeter.time += 1 / 60;
            const walking = greeter.time < 0.9;
            const x = greeter.x + (walking ? (0.9 - Math.max(greeter.time, 0)) * 18 : 0);
            const frame = kind * 4 + (walking ? Math.floor(greeter.time * 8) % 2 : 2);
            this.drawShadow(context, x + 12, CREW_Y + 31, 4);
            this.drawLit(context, 'extras_hd', 48, 64, frame, x, CREW_Y - 1, true);
        }
    }

    // How the wagon's been knocked about, over the top of its picture: patches sewn onto the
    // canvas once it's worn, then a long tear with a loose corner flapping once it's battered
    drawWagonWear(context, x, y, wear, moving) {
        if (wear < 1) return;

        const patch = (px, py, w, h, color) => {
            context.fillStyle = color;
            context.fillRect(x + px, y + py, w, h);
            context.fillStyle = 'rgba(70, 56, 44, 0.8)';
            for (let i = 0; i < w; i += 1.5) context.fillRect(x + px + i, y + py, 0.5, 0.5);         // stitches
            for (let i = 0; i < w; i += 1.5) context.fillRect(x + px + i, y + py + h - 0.5, 0.5, 0.5);
        };
        patch(14, 6, 5, 4, 'rgb(196, 176, 140)');
        patch(49, 12, 4, 3.5, 'rgb(170, 150, 118)');

        if (wear < 2) return;

        // A tear across the canvas, dark inside
        context.fillStyle = 'rgb(40, 30, 26)';
        const tear = [[54, 6], [54.5, 7], [55, 8], [55, 9], [55.5, 10], [56, 11], [56, 12]];
        for (const [tx, ty] of tear) context.fillRect(x + tx, y + ty, 1, 1);
        // The loose corner, flapping up as the wagon moves
        const flap = moving ? Math.sin(this.time * 9) * 1.2 : 0;
        context.fillStyle = 'rgb(222, 208, 178)';
        context.beginPath();
        context.moveTo(x + 56, y + 12);
        context.lineTo(x + 59, y + 12.5 - flap);
        context.lineTo(x + 57, y + 14);
        context.closePath();
        context.fill();
    }

    // In a fight or on a hunt: someone raises their rifle toward the left or right for a moment
    // and fires. Returns where the muzzle is, for the shot's flash and tracer.
    aim(index, left) {
        if (!this.aims) this.aims = new Map();
        this.aims.set(index, { until: this.time + AIM_SECONDS, left });
        return [CREW_X[index] - 8 + (left ? 1 : CREW_SIZE.width - 1), CREW_Y + 23];
    }

    aiming(index) {
        const aim = this.aims?.get(index);
        return aim && this.time < aim.until ? aim : null;
    }

    // Someone standing still breathes: every couple of seconds their shoulders rise half a
    // pixel. Each person at their own pace.
    breath(index) {
        return Math.sin(this.time * (1.9 + index * 0.23) + index * 1.7) > 0.55 ? -0.5 : 0;
    }

    // Now and then someone standing around glances back over their shoulder for a moment
    glancing(index) {
        if (!this.glances) this.glances = crew.members.map((_, i) => ({ wait: 3 + i * 2.7, until: 0 }));
        const glance = this.glances[index];
        if (!glance) return false;
        if (this.time > glance.wait && this.time > glance.until) {
            glance.until = this.time + 1.2 + (index % 3) * 0.4;
            glance.wait = glance.until + 6 + ((index * 7 + Math.floor(this.time)) % 9);
        }
        return this.time < glance.until && this.time > glance.until - 1.6;
    }

    // Draws a caravan sprite and remembers where it is, so its rim can catch the light
    // `shade` darkens it a little, for things further back
    drawLit(context, name, width, height, frame, x, y, flip = false, shade = 0) {
        if (shade > 0 && images[name]?.complete) {
            if (!this.shadeCanvas) this.shadeCanvas = document.createElement('canvas');
            const off = this.shadeCanvas;
            // Resizing a canvas reallocates it, so only when the sprite size changes
            if (off.width !== width || off.height !== height) {
                off.width = width;
                off.height = height;
            }
            const c = off.getContext('2d');
            c.globalCompositeOperation = 'source-over';
            c.clearRect(0, 0, width, height);
            c.imageSmoothingEnabled = false;
            c.drawImage(images[name], 0, frame * height, width, height, 0, 0, width, height);
            c.globalCompositeOperation = 'source-atop';
            c.fillStyle = `rgba(52, 40, 46, ${shade})`;
            c.fillRect(0, 0, width, height);
            drawFrameHD(context, off, width, height, 0, x, y, flip);
        } else {
            drawFrameHD(context, name, width, height, frame, x, y, flip);
        }
        this.rims.push({ name, width, height, frame, x, y, flip });
    }

    // A warm edge of light on the side of each sprite facing a low sun, or the campfire.
    // Built on its own layer in drawing order, so a sprite in front hides the rims of
    // whatever is behind it.
    drawRims(context, light) {
        // By day the sun edges everyone with light; at night on the road, the moon does, faintly
        const moonlit = !this.camp && this.sun && !this.sun.day && this.weather !== 'radstorm' && this.weather !== 'dust';
        if (!this.camp && !(this.sun && this.sun.day) && !moonlit) return;

        if (!this.rimLayer) this.rimLayer = document.createElement('canvas');
        const layer = this.rimLayer;
        if (layer.width !== context.canvas.width || layer.height !== context.canvas.height) {
            layer.width = context.canvas.width;
            layer.height = context.canvas.height;
        }
        // (the caravan and crew are all in the lower part of the picture: only that much is
        // cleared and copied across)
        const rimTop = CARAVAN_TOP * SCALE;
        const rimContext = layer.getContext('2d');
        rimContext.setTransform(1, 0, 0, 1, 0, 0);
        rimContext.clearRect(0, rimTop, layer.width, layer.height - rimTop);
        rimContext.setTransform(SCALE, 0, 0, SCALE, 0, 0);
        rimContext.imageSmoothingEnabled = false;
        let any = false;

        for (const rim of this.rims) {
            // This sprite covers the rims of anything behind it
            rimContext.globalCompositeOperation = 'destination-out';
            rimContext.globalAlpha = 1;
            drawFrameHD(rimContext, rim.name, rim.width, rim.height, rim.frame, rim.x, rim.y, rim.flip);

            const center = rim.x + rim.width / 4;
            let source;
            let strength;

            if (this.camp) {
                source = FIRE_LIGHT.x;
                strength = Math.max(0, 1 - Math.abs(center - source) / 170);
            } else if (this.sun && this.sun.day) {
                source = this.sun.x;
                strength = Math.min(1, light.rays * 1.1) * (1 - light.dark);
            } else if (moonlit) {
                source = this.sun.x;
                strength = 0.45 * light.stars * (this.weather === 'rain' ? 0.5 : 1);
            } else {
                continue;
            }

            if (strength < 0.05) continue;

            // Light from the left lights the left edges, unless the sprite is flipped. Someone
            // with the fire right behind them is edged with light on both sides.
            const fromLeft = source < center;
            const side = fromLeft !== rim.flip ? 'l' : 'r';
            rimContext.globalCompositeOperation = 'source-over';
            rimContext.globalAlpha = strength;
            drawFrameHD(rimContext, `${rim.name}_rim_${side}`, rim.width, rim.height, rim.frame, rim.x, rim.y, rim.flip);
            if (rim.backlit) {
                const other = side === 'l' ? 'r' : 'l';
                rimContext.globalAlpha = strength * 0.7;
                drawFrameHD(rimContext, `${rim.name}_rim_${other}`, rim.width, rim.height, rim.frame, rim.x, rim.y, rim.flip);
            }

            // Firelight wraps a little further round, like a torch on a figure in the dark:
            // a second, softer rim a pixel further in
            if (this.camp) {
                const inward = side === 'l' ? 0.5 : -0.5;
                rimContext.globalAlpha = strength * 0.45;
                drawFrameHD(rimContext, `${rim.name}_rim_${side}`, rim.width, rim.height, rim.frame, rim.x + inward, rim.y, rim.flip);
            }
            any = true;
        }

        if (any) {
            if (moonlit) {
                // The rims are painted warm, for the sun and the fire: moonlight is cold
                rimContext.setTransform(1, 0, 0, 1, 0, 0);
                rimContext.globalAlpha = 1;
                rimContext.globalCompositeOperation = 'source-in';
                rimContext.fillStyle = 'rgb(112, 136, 196)';
                rimContext.fillRect(0, rimTop, layer.width, layer.height - rimTop);
                rimContext.globalCompositeOperation = 'source-over';
            }
            context.save();
            context.setTransform(1, 0, 0, 1, 0, 0);
            context.globalCompositeOperation = 'lighter';
            context.globalAlpha = 1;
            context.drawImage(layer, 0, rimTop, layer.width, layer.height - rimTop, 0, rimTop, layer.width, layer.height - rimTop);
            context.restore();
        }

        context.globalAlpha = 1;
        context.globalCompositeOperation = 'source-over';
    }

    drawCaravan(context, frame) {
        const state = this.state;
        // Journeys saved before brahmin carried different loads get theirs now
        if (!state.loads) state.loads = newLoads();
        if (!state.hides) state.hides = newHides();
        const moving = !this.camp && !this.stopped;
        const wagon = this.camp ? CAMP_WAGON : WAGON;
        const brahminCount = Math.min(state.brahmin, 3);
        const brahmin = [0, 1, 2].filter((index) => index < brahminCount).map((index) => ({
            index,
            x: this.camp ? CAMP_BRAHMIN_X[index] : BRAHMIN[index].x,
            y: BRAHMIN[index].y,
        }));
        const walkers = state.crew.map((member, index) => ({ member, index }))
            .filter(({ member, index }) => member.alive && (this.camp || index !== DRIVER));
        const driving = !this.camp && state.crew[DRIVER].alive;

        // Shadows first, all on the ground
        this.drawShadow(context, wagon.x + 42, wagon.y + 39, 25);
        // Where each wheel meets the road, a small darker patch
        context.fillStyle = 'rgba(28, 18, 20, 0.3)';
        for (const [wx, half] of [[26, 7], [54, 6]]) {
            context.beginPath();
            context.ellipse(wagon.x + wx, wagon.y + 39.5, half, 1.2, 0, 0, Math.PI * 2);
            context.fill();
        }
        for (const beast of brahmin) this.drawShadow(context, beast.x + 18, beast.y + 31, 14);
        for (const { index } of walkers) {
            const x = this.camp ? CAMP_CREW_X[index] : CREW_X[index];
            this.drawShadow(context, x, CREW_Y + 31 + (this.camp ? CAMP_CREW_Y[index] : 0), 4);
        }

        // Harness: the wagon tongue running up to the lead brahmin's yoke, and chains between them
        if (!this.camp && brahmin.length) {
            context.strokeStyle = 'rgba(58, 42, 32, 1)';
            context.lineWidth = 1;
            context.beginPath();
            context.moveTo(wagon.x + WAGON_TONGUE.x - 2, wagon.y + WAGON_TONGUE.y);
            const inLine = brahmin.filter((beast) => beast.index < 2);
            for (const beast of inLine) context.lineTo(beast.x + BRAHMIN_YOKE.x, beast.y + BRAHMIN_YOKE.y + 3);
            context.stroke();
        }

        // (The clock can dip just below zero at the start of a day, so wrap round properly)
        const cycle = (count, length) => ((Math.floor(count) % length) + length) % length;
        const wheel = moving ? cycle(this.time * 16, WAGON_SIZE.frames) : 0;
        const swing = moving ? cycle(this.time * 3, WAGON_SWINGS) : 0;
        // The wagon looks as worn as it is: clean, then worn, then battered
        const wear = state.wagon >= 67 ? 0 : state.wagon >= 34 ? 1 : 2;
        // At camp it's parked, unhitched, its tongue down on the ground
        const wagonFrame = this.camp ? WAGON_WEARS_AT * WAGON_SWINGS * WAGON_SIZE.frames + wear
            : (wear * WAGON_SWINGS + swing) * WAGON_SIZE.frames + wheel;
        // A battered wagon rocks more, and lurches now and then
        const rock = moving && (Math.floor(frame / 14) % 3 === 0 || (wear === 2 && Math.floor(frame / 9) % 7 === 3)) ? -0.5 : 0;
        // Lanterns, for their glow at night: the wagon's (swinging with the frame) and any
        // hanging off a brahmin's load
        this.lanterns = [{ x: wagon.x + 63 + [0, 0.5, 0, -0.5][swing], y: wagon.y + 9.5 + rock }];
        // At camp, a lamp lit inside the wagon glows through the canvas
        this.wagonGlow = this.camp ? { x: wagon.x, y: wagon.y } : null;

        // Brahmin farther back are drawn first
        const drawBrahmin = (beast) => {
            let pose = 5;
            if (moving) pose = cycle(this.time * 6 + beast.index, 4);
            // At camp they lie down to rest, one getting up now and then; stopped on the road
            // they stand about and graze
            else if (this.camp) pose = (Math.floor(this.time / 4) + beast.index) % 5 === 0 ? 5 : 6;
            else if (this.stopped) pose = (Math.floor(this.time / 3) + beast.index) % 3 === 0 ? 4 : 5;
            // Standing about, now and then one flicks its tail and dips a head
            if (pose === 5 && cycle(this.time * 2 + beast.index * 3, 7) === 0) pose = 7;
            const hide = state.hides[beast.index] ?? 0;
            // The one walking behind the others is a little darker, further back
            const back = beast.y < 122 ? 0.2 : 0;
            this.drawLit(context, 'brahmin_hd', BRAHMIN_SIZE.width, BRAHMIN_SIZE.height, hide * BRAHMIN_POSES + pose, beast.x, beast.y, false, back);
            // Its load, in the same pose, on top
            const load = state.loads[beast.index] ?? 0;
            if (load === LOAD_WITH_LANTERN) {
                const sway = pose < 4 ? [0, 0.5, 0, -0.5][pose] : 0;
                this.lanterns.push({ x: beast.x + (pose === 4 ? 6.5 : 7.5) + sway, y: beast.y + (pose === 6 ? 8.5 : 3.5) + (pose === 1 || pose === 3 ? 0.5 : 0) });
            }
            this.drawLit(context, 'brahmin_loads_hd', BRAHMIN_SIZE.width, BRAHMIN_SIZE.height, load * BRAHMIN_POSES + pose, beast.x, beast.y, false, back);

            // Hitched up: a leather trace along its flank, from the collar back to the hip,
            // and a short chain from there to the brahmin or wagon behind
            if (!this.camp && beast.index < 2) {
                const collar = { x: beast.x + 27, y: beast.y + 15 };
                const hip = { x: beast.x + 11, y: beast.y + 21 };
                const behind = beast.index === 1 && brahmin[0]
                    ? { x: brahmin[0].x + 28, y: brahmin[0].y + 19 }
                    : { x: wagon.x + WAGON_TONGUE.x - 1, y: wagon.y + WAGON_TONGUE.y };
                context.strokeStyle = 'rgba(66, 44, 30, 1)';
                context.lineWidth = 0.8;
                context.beginPath();
                context.moveTo(collar.x, collar.y);
                context.quadraticCurveTo((collar.x + hip.x) / 2, hip.y + 1, hip.x, hip.y);
                context.stroke();
                context.strokeStyle = 'rgba(96, 90, 88, 1)';
                context.lineWidth = 0.6;
                context.setLineDash([1, 0.5]);
                context.beginPath();
                context.moveTo(hip.x, hip.y);
                context.quadraticCurveTo((hip.x + behind.x) / 2, Math.max(hip.y, behind.y) + 2, behind.x, behind.y);
                context.stroke();
                context.setLineDash([]);
                context.fillStyle = 'rgba(190, 180, 160, 1)';
                context.fillRect(collar.x - 0.5, collar.y - 0.5, 1, 1);          // the ring on the collar
                // A wooden yoke across the tops of both necks
                const dip = pose === 1 || pose === 3 ? 0.5 : 0;
                context.strokeStyle = 'rgba(92, 62, 40, 1)';
                context.lineWidth = 1.6;
                context.beginPath();
                context.moveTo(beast.x + 24, beast.y + 12.5 + dip);
                context.quadraticCurveTo(beast.x + 27.5, beast.y + 10 + dip, beast.x + 31, beast.y + 11 + dip);
                context.stroke();
                context.strokeStyle = 'rgba(156, 114, 74, 1)';
                context.lineWidth = 0.5;
                context.beginPath();
                context.moveTo(beast.x + 24.5, beast.y + 11.8 + dip);
                context.quadraticCurveTo(beast.x + 27.5, beast.y + 9.4 + dip, beast.x + 30.5, beast.y + 10.4 + dip);
                context.stroke();
            }
        };
        brahmin.filter((beast) => beast.y < 122).forEach(drawBrahmin);

        this.drawGreeters(context);
        this.drawPassersby(context);
        this.drawLit(context, 'wagon_hd', WAGON_SIZE.width, WAGON_SIZE.height, wagonFrame, wagon.x, wagon.y + rock);
        this.drawWagonWear(context, wagon.x, wagon.y + rock, wear, moving);

        if (moving) {
            // Dust kicked up by the brahmin's hooves and the wheels: soft puffs that swell and
            // fade as they drift back
            for (const beast of brahmin) {
                this.drawPuff(context, beast.x + 8, beast.y + 30, (frame + beast.index * 9) % 20, 20, 0.35);
            }
            for (let index = 0; index < 3; ++index) {
                this.drawPuff(context, wagon.x + 20, wagon.y + 38, (frame + index * 8) % 24, 24, 0.5);
            }
        }

        if (driving) {
            const x = CREW_X[DRIVER] - 8;
            this.drawLit(context, 'crew_hd', CREW_SIZE.width, CREW_SIZE.height, crew.members[DRIVER].art * CREW_SIZE.frames + POSE_SIT, x, DRIVER_Y + rock);
        }

        brahmin.filter((beast) => beast.y >= 122).forEach(drawBrahmin);

        // Reins from the driver's hands to the lead brahmin's head, sagging a little
        if (driving && brahmin.length) {
            const lead = brahmin.filter((beast) => beast.index < 2).pop() || brahmin[0];
            const fromX = CREW_X[DRIVER] - 8 + DRIVER_HANDS.x;
            const fromY = DRIVER_Y + DRIVER_HANDS.y + rock;
            const toX = lead.x + BRAHMIN_HEAD.x;
            const toY = lead.y + BRAHMIN_HEAD.y;
            context.strokeStyle = 'rgba(52, 36, 28, 0.9)';
            context.lineWidth = 0.5;
            context.beginPath();
            context.moveTo(fromX, fromY);
            context.quadraticCurveTo((fromX + toX) / 2, Math.max(fromY, toY) + 5, toX, toY);
            context.stroke();
        }

        for (const { index } of walkers) {
            const base = crew.members[index].art * CREW_SIZE.frames;

            if (this.camp) {
                const x = CAMP_CREW_X[index];
                const y = CREW_Y + CAMP_CREW_Y[index];
                const flip = x > CAMP_FIRE.x + 16;
                const sitting = CAMP_SITTING.includes(index);

                // Some of the crew sit by the fire: on an ammo crate, or a log
                if (sitting) {
                    const left = x - 8 + (flip ? 6 : 3);
                    const top = y + 21;
                    if (index % 2) {
                        context.fillStyle = 'rgb(118, 86, 58)';
                        context.fillRect(left, top, 8, 10);
                        context.fillStyle = 'rgb(150, 112, 74)';
                        context.fillRect(left, top, 8, 1.5);
                        context.fillStyle = 'rgb(84, 60, 42)';
                        context.fillRect(left, top + 4, 8, 0.5);
                        context.fillRect(left + (flip ? 0 : 7.5), top, 0.5, 10);
                    } else {
                        context.fillStyle = 'rgb(96, 70, 50)';
                        context.beginPath();
                        context.ellipse(left + 4, top + 6.5, 7, 3.5, 0, 0, Math.PI * 2);
                        context.fill();
                        context.fillStyle = 'rgb(140, 104, 70)';
                        context.beginPath();
                        context.ellipse(left + (flip ? 10.5 : -2.5), top + 6.5, 1.5, 3.2, 0, 0, Math.PI * 2);
                        context.fill();
                        context.fillStyle = 'rgb(122, 90, 62)';
                        context.fillRect(left - 2, top + 3.2, 12, 0.8);
                    }
                }

                this.drawLit(context, 'crew_hd', CREW_SIZE.width, CREW_SIZE.height, base + (sitting ? POSE_SIT : POSE_STAND), x - 8,
                    y + this.breath(index), this.glancing(index) ? !flip : flip);
            } else if (this.stopped) {
                const aim = this.aiming(index);
                this.drawLit(context, 'crew_hd', CREW_SIZE.width, CREW_SIZE.height, base + (aim ? POSE_AIM : POSE_STAND), CREW_X[index] - 8,
                    CREW_Y + (aim ? 0 : this.breath(index)), aim ? aim.left : false);
            } else {
                const step = (Math.floor(this.time * 12) + index * 3) % 8;
                this.drawLit(context, 'crew_hd', CREW_SIZE.width, CREW_SIZE.height, base + step, CREW_X[index] - 8, CREW_Y);
            }
        }
    }

    destroy() {
        this.hud.innerHTML = '';
        audio.ambience(null);                     // the rain stops with the scene
        // Let go of the offscreen canvases now: iOS limits canvas memory and frees it lazily
        for (const canvas of [this.layer, this.rimLayer, this.shadeCanvas, this.shimmerCanvas, this.fireCanvas]) {
            if (canvas) canvas.width = canvas.height = 0;
        }
    }
}
