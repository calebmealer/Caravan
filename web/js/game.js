// The game's flow: the title, the start of the journey, the trail, towns, and the end.

import * as rules from '../data/rules.js';
import * as text from '../data/text.js';
import { landmarks } from '../data/trail.js';
import { items as storeItems } from '../data/store.js';
import { goods, curios } from '../data/market.js';
import * as crewData from '../data/crew.js';
import * as audio from './audio.js';
import * as save from './save.js';
import * as ui from './ui.js';
import * as crew from './crew.js';
import { Scene, SCALE } from './scene.js';
import { drawFrame, images } from './assets.js';
import { drawPlace, drawRoute } from './pipview.js';
import { drawCrewPortrait } from './portrait.js';
import { dateText } from './calendar.js';
import { showMap } from './map.js';
import { advanceDay, forecast, startDay, weatherTally, cargoCapacity, cargoUsed, checkStatus, dayPace, milesToNextLandmark, milesToday, newCaravan, trailLength, isSight, atSight, atTown } from './caravan.js';
import { runEvent, pickEvent, eventTitle, eventNamed } from './events.js';
import { fight } from './fight.js';
import { hunt, canHunt } from './hunt.js';
import * as hunting from '../data/hunting.js';
import { escapeHtml, fill, withName } from './util.js';

let canvas;
let hud;
let stage;
let tapped = false;

export function init(stageElement, canvasElement, hudElement) {
    stage = stageElement;
    canvas = canvasElement;
    hud = hudElement;

    // A tap anywhere counts (to start, or to stop the wagon), not just on the picture,
    // which matters when the phone is upright and the game only fills a band of it
    document.addEventListener('pointerdown', () => {
        tapped = true;
        audio.unlock();
    });

    // iOS only lets sound start from the end of a tap (touchend or click), not its start,
    // so try again then too, anywhere on the page; and wake it after a call or app switch
    for (const type of ['pointerup', 'touchend', 'click', 'keydown']) {
        document.addEventListener(type, () => audio.unlock(), { capture: true, passive: true });
    }
    // Space or Enter with no button to press does what a tap does (stop the wagon, skip on)
    document.addEventListener('keydown', (event) => {
        if ((event.key === ' ' || event.key === 'Enter') && !event.repeat && !(document.activeElement instanceof HTMLButtonElement)) tapped = true;
    });
    document.addEventListener('visibilitychange', () => {
        if (!document.hidden) audio.unlock();
    });
}

// Runs step(seconds) every frame until it returns false
function animate(step) {
    return new Promise((resolve) => {
        let last = performance.now();

        const frame = (now) => {
            // (clamped both ways: the first frame's timestamp can come in slightly early)
            const seconds = Math.min(Math.max((now - last) / 1000, 0), 0.1);
            last = now;

            if (step(seconds) === false) {
                resolve();
                return;
            }

            requestAnimationFrame(frame);
        };

        requestAnimationFrame(frame);
    });
}

// ---- Title ------------------------------------------------------------------------

// The stop the title screen's shortcut starts at, or -1 if there isn't one
// The stop the title's shortcut starts at, or -1: not the first stop (that's a normal start)
// or the last (there'd be no trail left)
const shortcutStop = () => {
    const index = rules.shortcutStart ? landmarks.findIndex((stop) => stop.name === rules.shortcutStart) : -1;
    return index > 0 && index < landmarks.length - 1 && landmarks[index].town ? index : -1;
};

// A new journey that starts at a later stop, for trying out the end of the trail
function shortcutCaravan() {
    const index = shortcutStop();
    const state = newCaravan();
    state.miles = landmarks[index].mile;
    state.nextLandmark = index + 1;
    // Arrive on about the day a steady trip would get there
    state.day = 1 + Math.round(state.miles / rules.paces[rules.defaultPace].miles);
    return { state, index };
}

// The crew around a campfire under the stars. Returns true to continue a saved journey.
async function title() {
    const scenery = newCaravan();
    scenery.brahmin = 3;
    scenery.food = 100;
    scenery.water = 100;
    ui.hidePanel();
    const scene = new Scene(canvas, hud, scenery, { camp: true, logo: true });
    const menu = document.createElement('div');
    menu.className = 'title-menu';
    hud.appendChild(menu);
    const footer = document.createElement('div');
    footer.className = 'title-footer';
    footer.textContent = text.titleFooter;
    hud.appendChild(footer);

    let choice = null;
    let started = false;
    let saved = null;               // the journey there is to continue, once that's known
    let known = false;
    let confirming = null;          // the fresh start being asked about, while there's a journey to lose

    // Look for a saved journey straight away, so it's usually known by the time the
    // player taps. The menu waits for the answer, so nothing moves under a finger.
    save.peek().then((found) => {
        saved = found;
        known = true;
        if (started) drawMenu();
    });

    const drawMenu = () => {
        if (!known) {
            menu.innerHTML = `<div class="title-note">${escapeHtml(text.titleLooking)}</div>`;
            return;
        }

        // Starting over with a journey saved asks first, and says what would be lost
        const where = saved ? fill(text.titleSaved, { day: saved.day, miles: saved.miles, total: trailLength }) : '';
        const fresh = [[text.titleNew, false]];
        if (shortcutStop() >= 0) fresh.push([fill(text.titleShortcut, { name: rules.shortcutStart }), 'shortcut']);
        const options = confirming !== null ? [[text.titleKeep, 'keep'], [text.titleStartOver, confirming]] :
            saved ? [[text.titleContinue, true], ...fresh] : fresh;
        const note = confirming !== null ? fill(text.titleConfirm, { where }) : where;

        menu.innerHTML = (note ? `<div class="title-note">${escapeHtml(note)}</div>` : '') + options.map(([label], index) =>
            `<button type="button" class="title-option" data-index="${index}">${escapeHtml(label)}</button>`).join('');
        menu.querySelectorAll('button').forEach((button) => {
            button.addEventListener('click', (event) => {
                event.stopPropagation();
                audio.play('select');
                const picked = options[Number(button.dataset.index)][1];

                if (picked === 'keep') {
                    confirming = null;
                    drawMenu();
                } else if (saved && confirming === null && picked !== true) {
                    confirming = picked;
                    drawMenu();
                } else {
                    choice = picked;
                }
            });
        });
        if (matchMedia('(hover: hover)').matches) menu.querySelector('button')?.focus({ preventScroll: true });
    };

    const showMenu = () => {
        started = true;
        // (the crew stop talking once the menu is up: their bubbles would sit behind it)
        scene.quiet = true;
        scene.bubble.hidden = true;
        audio.unlock();
        audio.music('campfire');
        drawMenu();
    };

    menu.innerHTML = `<div class="tap-to-start">${escapeHtml(text.titleTapToStart)}</div>`;
    tapped = false;
    ui.fadeIn();

    const keys = (event) => {
        if (!started && (event.key === 'Enter' || event.key === ' ')) showMenu();
    };
    document.addEventListener('keydown', keys);

    await animate((seconds) => {
        if (!started && tapped) showMenu();

        scene.update(seconds, 0);
        scene.render();
        return choice === null;
    });

    document.removeEventListener('keydown', keys);
    await ui.fadeOut();
    // The last frame stays on the canvas behind the screens that follow: leave it without the logo
    scene.logo = false;
    scene.render();
    scene.destroy();
    return choice;
}

// ---- Starting out -------------------------------------------------------------------

async function intro() {
    // Each page with a picture on the Pip-Boy: where you're going, what you've got, where you start
    const pictures = [{ place: landmarks[landmarks.length - 1].art }, { caravan: true }, { place: landmarks[0].art }];
    for (const [index, page] of text.intro.entries()) await ui.pages(page.heading, page.body, [], pictures[index] || null);
}

async function traits(state) {
    const picked = await ui.choose({
        heading: text.traitsHeading,
        options: [
            { label: text.traitWild, description: text.traitWildDescription, icon: 14 },
            { label: text.traitNone, description: text.traitNoneDescription, icon: 20 },
        ],
    });
    state.wildWasteland = picked === 0;
}

// Hiring the crew: pick hireCount of the roster to come along. Marlow (you) always goes.
// Laid out like the Pip-Boy's lists: names on the left, whoever's picked in full on the right.
async function hire(state) {
    const roster = crewData.roster;
    const chosen = new Set(state.hired.slice(1).map((name) => roster.findIndex((person) => person.name === name)).filter((index) => index > 0));
    let looking = [...chosen][0] || 1;

    await ui.screen('', (element, done) => {
        const draw = () => {
            const rows = roster.map((person, index) => {
                if (index === 0) return '';
                const on = chosen.has(index);
                return `<li><button type="button" class="crew-row hire-row${index === looking ? ' current' : ''}${on ? ' hired' : ''}" data-look="${index}">` +
                    `<canvas class="portrait" width="56" height="56" data-face="${index}"></canvas>` +
                    `<span class="crew-row-info"><span class="crew-row-name">${escapeHtml(person.name)}</span>` +
                    `<span class="dim hire-role">${escapeHtml(person.role || '')}</span></span>` +
                    `<span class="hire-mark">${on ? '■' : '□'}</span></button></li>`;
            }).join('');

            const person = roster[looking];
            const special = person.special.map((value, stat) =>
                `<div class="special-row"><span class="special-letter">${crewData.specialLetters[stat]}</span>` +
                `<span class="special-name">${crewData.specialNames[stat]}</span><span class="pip-segments">${'<i class="on"></i>'.repeat(value)}${'<i></i>'.repeat(10 - value)}</span><span class="special-value">${value}</span></div>`).join('');
            const on = chosen.has(looking);
            const full = chosen.size >= crewData.hireCount;

            element.innerHTML = `<header class="panel-head"><h1>${escapeHtml(crewData.hireHeading)}</h1>` +
                `<div class="caps">${fill(crewData.hirePicked, { n: chosen.size, total: crewData.hireCount })}</div></header>` +
                '<div class="panel-body crew-body hire-body">' +
                `<ul class="crew-list hire-list">${rows}</ul>` +
                '<section class="crew-card">' +
                `<div class="crew-card-top"><canvas class="portrait big" width="56" height="56" data-face="${looking}"></canvas>` +
                `<div class="crew-card-words"><div class="crew-card-name">${escapeHtml(person.name)} <span class="dim">${escapeHtml(person.role || '')}</span></div>` +
                `<div class="crew-card-about">${escapeHtml(person.description)}</div>` +
                (person.perk ? `<div class="crew-card-status warn">${escapeHtml(person.perk)}</div>` : '') + '</div></div>' +
                `<div class="special-grid">${special}</div>` +
                '<canvas class="lineup" width="560" height="136"></canvas>' +
                '<div class="treat">' +
                `<button type="button" class="step" data-toggle ${!on && full ? 'disabled' : ''}>${on ? 'Let go' : 'Hire'}</button>` +
                `<button type="button" class="continue hire-done" data-done ${full ? '' : 'disabled'}>${escapeHtml(crewData.hireDone)} ›</button>` +
                '</div></section></div>';

            element.querySelectorAll('canvas[data-face]').forEach((canvas) => {
                drawFrame(canvas.getContext('2d'), 'portraits_hd', 56, 56, Number(canvas.dataset.face), 0, 0);
            });

            // Everyone looking for work, standing in a row: the ones you've hired in full
            // color, the rest in shadow, and a mark under whoever you're looking at
            const lineup = element.querySelector('.lineup');
            const pen = lineup.getContext('2d');
            pen.imageSmoothingEnabled = false;
            roster.forEach((hand, index) => {
                if (index === 0) return;
                const x = (index - 1) * 70 + 3;
                pen.globalAlpha = chosen.has(index) ? 1 : 0.3;
                pen.drawImage(images.crew_hd, 0, (index * 11 + 8) * 64, 32, 64, x, 0, 64, 128);
                pen.globalAlpha = 1;
                if (index === looking) {
                    pen.fillStyle = '#5dff8a';
                    pen.fillRect(x + 12, 131, 40, 4);
                }
            });
            lineup.addEventListener('click', (event) => {
                const box = lineup.getBoundingClientRect();
                const picked = Math.floor((event.clientX - box.left) / box.width * 8) + 1;
                if (picked < 1 || picked >= roster.length || picked === looking) return;
                looking = picked;
                audio.play('blip');
                draw();
            });

            element.querySelectorAll('[data-look]').forEach((button) => button.addEventListener('click', () => {
                looking = Number(button.dataset.look);
                audio.play('blip');
                draw();
                element.querySelector(`[data-look="${looking}"]`)?.focus({ preventScroll: true });
            }));

            element.querySelector('[data-toggle]').addEventListener('click', () => {
                if (chosen.has(looking)) chosen.delete(looking);
                else if (chosen.size < crewData.hireCount) chosen.add(looking);
                audio.play('select');
                draw();
            });

            element.querySelector('[data-done]').addEventListener('click', () => {
                if (chosen.size !== crewData.hireCount) return;
                audio.play('select');
                done();
            });
        };

        draw();
    });

    // In roster order, except that Big Tom (if he's coming) takes the second place, which is
    // the one that drives the wagon
    const hands = [...chosen].sort((a, b) => a - b).map((index) => roster[index].name);
    const driver = hands.indexOf('Big Tom');
    if (driver >= 0 && driver !== 1) hands.splice(1, 0, ...hands.splice(driver, 1));
    const names = [roster[0].name, ...hands];
    state.hired = crew.setCrew(names);
    state.crew = crew.members.map(() => crew.newMember());
}

// ---- Towns ---------------------------------------------------------------------------

const supplyPrice = (item, percent) => crew.barterPrice(Math.floor((item.price * percent + 50) / 100));

// `bought` is what's been bought so far on this visit to the town, which can be put back
async function supplies(state, percent, bought) {
    let selected = 0;

    await ui.screen('', (element, done) => {
        const draw = () => {
            const rows = storeItems.map((item, index) => {
                const amount = state[item.stock];
                return `<tr class="${index === selected ? 'current' : ''}" data-index="${index}">` +
                    `<th>${ui.optionIcon(index)}${escapeHtml(item.name)}</th>` +
                    `<td class="num${amount ? '' : ' dim'}">${amount}${item.unit ? ' ' + item.unit : ''}</td>` +
                    `<td class="num dim">${supplyPrice(item, percent)}c</td>` +
                    `<td class="steppers"><button type="button" class="step" data-change="-1" data-index="${index}" ${bought[index] ? '' : 'disabled'}>−</button>` +
                    `<button type="button" class="step" data-change="1" data-index="${index}">+</button></td></tr>`;
            }).join('');
            const bundle = storeItems[selected].bundle > 1 ? ` Each + buys ${storeItems[selected].bundle}.` : '';

            element.innerHTML = `<header class="panel-head"><h1>${escapeHtml(text.storeHeading)}</h1>` +
                `<div class="caps">${state.caps} caps</div></header>` +
                `<div class="panel-body split store"><table class="ledger"><tbody>${rows}</tbody></table>` +
                `<div class="aside"><div class="pip-item-view"><canvas class="pip-item" width="64" height="64"></canvas>` +
                `<div class="pip-item-name">${escapeHtml(storeItems[selected].name)}</div></div>` +
                `<p>${escapeHtml(storeItems[selected].tip)}${escapeHtml(bundle)}</p>` +
                `<p class="dim">${escapeHtml(text.storeReturnTip)}</p>` +
                `<button type="button" class="continue" data-done>${escapeHtml(text.done)} ›</button></div></div>`;

            drawFrame(element.querySelector('.pip-item').getContext('2d'), 'pip_items', 64, 64, selected, 0, 0);
            ui.drawOptionIcons(element);

            element.querySelectorAll('tr').forEach((row) => row.addEventListener('click', () => {
                selected = Number(row.dataset.index);
                draw();
            }));

            element.querySelectorAll('.step').forEach((button) => button.addEventListener('click', (event) => {
                event.stopPropagation();
                const index = Number(button.dataset.index);
                const item = storeItems[index];
                const price = supplyPrice(item, percent);
                selected = index;

                if (button.dataset.change === '1' && state.caps >= price) {
                    state[item.stock] += item.bundle;
                    bought[index] += item.bundle;
                    state.caps -= price;
                    // (nobody's thirsty with water in the wagon)
                    if (item.stock === 'water') state.crew.forEach((member) => { member.dehydrated = false; });
                    audio.play('caps');
                } else if (button.dataset.change === '-1' && bought[index] >= item.bundle) {
                    state[item.stock] -= item.bundle;
                    bought[index] -= item.bundle;
                    state.caps += price;
                    audio.play('caps');
                }

                draw();
            }));

            element.querySelector('[data-done]').addEventListener('click', () => {
                audio.play('select');
                done();
            });
        };

        draw();
    }, { back: () => null });
}

async function trade(state, town) {
    let selected = 0;
    let warning = '';

    await ui.screen('', (element, done) => {
        const draw = () => {
            const rows = goods.map((good, index) => {
                const price = town.goods[index];
                return `<tr class="${index === selected ? 'current' : ''}${price ? '' : ' dim'}" data-index="${index}">` +
                    `<th>${ui.optionIcon(7 + index)}${escapeHtml(good.name)}</th><td class="num">${state.goods[index]}</td>` +
                    `<td class="num">${price ? crew.barterPrice(price) : '–'}</td>` +
                    `<td class="num">${price ? crew.barterSellPrice(price) : '–'}</td>` +
                    `<td class="steppers"><button type="button" class="step" data-change="-1" data-index="${index}" ${price && state.goods[index] ? '' : 'disabled'}>Sell</button>` +
                    `<button type="button" class="step" data-change="1" data-index="${index}" ${price ? '' : 'disabled'}>Buy</button></td></tr>`;
            }).join('');

            element.innerHTML = `<header class="panel-head"><h1>${escapeHtml(text.tradeHeading)}</h1>` +
                `<div class="caps">${state.caps} caps · cargo ${cargoUsed(state)}/${cargoCapacity(state)}</div></header>` +
                `<div class="panel-body split store"><table class="ledger"><thead><tr><th></th><td class="num dim">Have</td>` +
                `<td class="num dim">Buy</td><td class="num dim">Sell</td><td></td></tr></thead><tbody>${rows}</tbody></table>` +
                `<div class="aside"><div class="pip-item-view"><canvas class="pip-item" width="64" height="64"></canvas>` +
                `<div class="pip-item-name">${escapeHtml(goods[selected].name)}</div></div>` +
                `<p${warning ? ' class="message"' : ''}>${escapeHtml(warning || goods[selected].description)}</p>` +
                `<button type="button" class="continue" data-done>${escapeHtml(text.done)} ›</button></div></div>`;

            drawFrame(element.querySelector('.pip-item').getContext('2d'), 'pip_items', 64, 64, 7 + selected, 0, 0);
            ui.drawOptionIcons(element);

            element.querySelectorAll('tbody tr').forEach((row) => row.addEventListener('click', () => {
                selected = Number(row.dataset.index);
                warning = town.goods[selected] ? '' : text.tradeNotHere;
                draw();
            }));

            element.querySelectorAll('.step').forEach((button) => button.addEventListener('click', (event) => {
                event.stopPropagation();
                const index = Number(button.dataset.index);
                const price = town.goods[index];
                selected = index;
                warning = '';

                if (button.dataset.change === '1') {
                    const cost = crew.barterPrice(price);

                    if (cargoUsed(state) >= cargoCapacity(state)) {
                        warning = text.tradeFull;
                    } else if (state.caps < cost) {
                        warning = text.townCantAfford;
                    } else {
                        ++state.goods[index];
                        state.caps -= cost;
                        audio.play('caps');
                    }
                } else if (state.goods[index] > 0) {
                    --state.goods[index];
                    state.caps += crew.barterSellPrice(price);
                    audio.play('caps');
                }

                draw();
            }));

            element.querySelector('[data-done]').addEventListener('click', () => {
                audio.play('select');
                done();
            });
        };

        draw();
    }, { back: () => null });
}

function repair(state) {
    let points = 100 - state.wagon;

    if (!points) return text.townRepairNone;

    points = Math.min(points, Math.floor(state.caps / rules.repairCost));

    if (!points) return text.townCantAfford;

    state.wagon += points;
    state.caps -= points * rules.repairCost;
    audio.play('caps');
    return state.wagon < 100 ? text.townRepairPartial : text.townRepairDone;
}

function doctor(state) {
    const needed = state.crew.some((member) => member.alive && (member.health < rules.maxHealth || member.injured || member.sick));

    if (!needed) return text.townDoctorNone;

    const cost = crew.living(state) * rules.doctorCost;

    if (state.caps < cost) return text.townCantAfford;

    state.caps -= cost;
    audio.play('caps');

    for (const member of state.crew) {
        if (member.alive) {
            member.injured = false;
            member.sick = false;
            crew.changeHealth(member, rules.doctorHeal, member.cause);
        }
    }

    return text.townDoctorDone;
}

// A town's menu. `starting` is for Shady Sands, before the journey begins.
async function town(state, index, starting) {
    const place = landmarks[index];
    const bought = storeItems.map(() => 0);        // so a purchase can be undone until you leave town
    let selected = 0;
    audio.music('campfire');

    while (true) {
        const options = [
            { action: 'supplies', icon: 1, label: text.townSupplies, description: fill(text.townSuppliesTip, { n: place.supplies }) },
            { action: 'trade', icon: 12, label: text.townTrade, description: fill(text.townTradeTip, { n: `${cargoUsed(state)} of ${cargoCapacity(state)}` }) },
        ];

        if (!starting) {
            options.push(
                { action: 'repair', icon: 3, label: text.townRepair, description: fill(text.townRepairTip, { n: state.wagon, cost: (100 - state.wagon) * rules.repairCost }) },
                { action: 'doctor', icon: 8, label: text.townDoctor, description: fill(text.townDoctorTip, { cost: crew.living(state) * rules.doctorCost }) });
        }

        options.push({ action: 'map', icon: 15, label: text.townMap, description: text.townMapTip });
        options.push({ action: 'leave', icon: 17, label: starting ? text.townStart : text.townLeave, description: starting ? text.townStartTip : text.townLeaveTip });

        // Beside the menu, the town on the Pip-Boy, and what things cost here
        const facts = [
            [text.townPrices, `${place.supplies}%`], [text.townCargo, `${cargoUsed(state)}/${cargoCapacity(state)}`],
            ...(starting ? [] : [[text.townRepairCost, `${(100 - state.wagon) * rules.repairCost}c`],
                [text.townDoctorCost, `${crew.living(state) * rules.doctorCost}c`]]),
        ];
        const aside = {
            html: '<canvas class="pip-picture" width="240" height="130"></canvas>' +
                `<dl class="status pip-facts">${facts.map(([label, value]) => `<div><dt>${escapeHtml(label)}</dt><dd>${escapeHtml(value)}</dd></div>`).join('')}</dl>`,
            draw: (element) => drawPlace(element.querySelector('.pip-picture'), place.art),
        };
        const choice = await ui.choose({ heading: place.name, options, selected, aside, readout: `${state.caps} caps` });
        selected = choice;
        const action = options[choice].action;

        if (action === 'map') {
            await showMap(state);
        } else if (action === 'supplies') {
            await supplies(state, place.supplies, bought);
        } else if (action === 'trade') {
            await trade(state, place);
        } else if (action === 'repair') {
            await ui.notice(place.name, repair(state));
        } else if (action === 'doctor') {
            await ui.notice(place.name, doctor(state));
        } else if (state.brahmin > 0) {
            return;
        } else {
            await ui.notice(place.name, text.townNeedBrahmin);
        }
    }
}

// ---- The trail ---------------------------------------------------------------------------

async function announceDeaths(state) {
    // Each loss on its own page, with their face (as they were) faded beside a grave marker
    for (const { index, text: page } of crew.takeDeaths(state)) {
        audio.play('toll');
        await ui.pages(crewData.deathHeading, page, [], { person: crew.members[index].art, dead: true });
    }
}

// Travels day after day until something needs the player's attention
async function travel(state) {
    await ui.fadeOut();
    ui.hidePanel();
    const weather = startDay(state);
    save.store(state);                  // the day's weather is set; reloading can't change it

    // A radstorm at dawn can be the end of someone: no day's travel after that
    if (checkStatus(state) !== 'traveling') return { message: weather.message, event: -1, reachedLandmark: false, result: checkStatus(state) };

    const scene = new Scene(canvas, hud, state);
    let dayTime = 0;
    let result = null;
    tapped = false;
    scene.showBanner(weather.message, weather.icon);
    ui.fadeIn();

    // Sights go by on the road. While one is within today's travel (or just behind), a tap
    // stops the caravan there for the day instead of stopping it where it is.
    let dayStart = state.miles;
    let endProgress = 0;
    let stopAt = -1;
    let told = { ahead: -1, passed: -1 };
    // Where the caravan is along today's road: at its day's pace, until it reaches a town
    const where = () => dayStart + Math.min(dayPace(state) * Math.min(dayTime / rules.daySeconds, 1), milesToday(state));
    const sightInReach = () => {
        for (let index = state.nextLandmark; isSight(index); ++index) {
            const mile = landmarks[index].mile;
            if (mile > dayStart + milesToday(state)) break;
            if (mile > dayStart && mile + rules.sightStopGrace >= where()) return index;
        }
        return -1;
    };

    await animate((seconds) => {
        const sight = stopAt >= 0 ? stopAt : sightInReach();

        if (tapped) {
            tapped = false;

            // Once it's pulling up at a sight, further taps wait for it to get there
            if (stopAt < 0) {
                if (sight < 0) return false;

                stopAt = sight;
                scene.showBanner(fill(text.sightStopping, { name: landmarks[sight].name }));
            }
        }

        dayTime += seconds;

        // Pulled up at the sight, or reached a town: the day's travel ends there, at whatever
        // time of day it got there
        const townToday = milesToday(state) < dayPace(state);
        const arrived = (stopAt >= 0 && where() >= landmarks[stopAt].mile) ||
            (townToday && dayPace(state) * dayTime / rules.daySeconds >= milesToday(state));

        if (!arrived && sight >= 0 && stopAt < 0) {
            if (where() < landmarks[sight].mile && told.ahead !== sight) {
                told.ahead = sight;
                scene.showBanner(fill(text.sightAhead, { name: landmarks[sight].name }));
            } else if (where() >= landmarks[sight].mile && told.passed !== sight) {
                told.passed = sight;
                scene.discover(landmarks[sight].name, text.sightPassed, true);
            }
        }

        if (dayTime >= rules.daySeconds || arrived) {
            endProgress = Math.min(dayTime / rules.daySeconds, 1);
            dayTime = arrived ? 0 : dayTime - rules.daySeconds;
            result = advanceDay(state, false, stopAt);
            stopAt = -1;
            dayStart = state.miles;
            told = { ahead: -1, passed: -1 };

            // An arrival or event waiting to be shown is saved with the day, so reloading
            // on its page (or iOS closing the tab) shows it again instead of skipping it
            if (result.reachedLandmark || result.event >= 0) state.pending = pendingOf(result);
            save.store(state);

            // Minor news shows as a banner while the caravan keeps moving; events,
            // arrivals, deaths, and the end of the journey still stop it
            const important = result.event >= 0 || result.reachedLandmark || result.death || result.result !== 'traveling';

            if (result.message && !important) {
                scene.showBanner(result.message, result.icon);
                result.stop = false;
                result.message = '';           // shown; the trail menu needn't repeat it
            }

            if (result.stop) return false;

            const weather = startDay(state);
            save.store(state);
            scene.newDay(state);
            scene.showBanner(weather.message, weather.icon);
        }

        scene.update(seconds, dayTime / rules.daySeconds);
        scene.render();
        return true;
    });

    // Pulling up at a stop: the caravan stands a moment in front of it while its name comes
    // up, before the Pip-Boy page about it (a tap moves on)
    if (result?.reachedLandmark && !result.death) {
        scene.arrive(landmarks[result.landmark]);
        scene.discover(landmarks[result.landmark].name);
        tapped = false;
        let held = 0;
        await animate((seconds) => {
            held += seconds;
            scene.update(seconds, endProgress);
            scene.render();
            return held < rules.arrivalSeconds && !(tapped && held > 0.4);
        });
    }

    await ui.fadeOut();
    scene.destroy();
    return result || { message: '', event: -1, reachedLandmark: false, result: 'traveling' };
}

// Resting: the crew around the campfire for a few seconds, then the day passes
async function rest(state) {
    await ui.fadeOut();
    ui.hidePanel();
    const weather = startDay(state, true);
    const scene = new Scene(canvas, hud, state, { camp: true });
    // The day's weather is the news if there is any; otherwise, a quiet day's rest
    scene.showBanner(weather.message || text.msgRested, weather.message ? weather.icon : null);
    let elapsed = 0;
    tapped = false;
    ui.fadeIn();

    await animate((seconds) => {
        elapsed += seconds;
        scene.update(seconds, 0);
        scene.render();
        return elapsed < rules.restSeconds && !(tapped && elapsed > 0.5);
    });

    await ui.fadeOut();
    scene.destroy();
    return advanceDay(state, true);
}

function statusHtml(state, withMiles = true) {
    const rows = [
        ['Next stop', `${landmarks[state.nextLandmark].name}, ${milesToNextLandmark(state)} mi`],
        ...(withMiles ? [['Traveled', `${state.miles} of ${trailLength} mi`]] : []),
        ['Food', `${state.food} lb`], ['Water', `${state.water} bottles`],
        ['Crew health', crew.healthWord(crew.averageHealth(state))], ['Wagon', `${state.wagon}%`],
        ['Pace', rules.paces[state.pace].name], ['Rations', rules.rations[state.rations].name],
        [text.forecastLabel, text.forecasts[forecast(state) || 'clear']],
    ];
    return `<dl class="status">${rows.map(([label, value]) => `<div><dt>${label}</dt><dd>${escapeHtml(value)}</dd></div>`).join('')}</dl>`;
}

async function trailMenu(state, message) {
    const options = [
        ['continue', text.menuContinue], ['supplies', text.menuSupplies], ['crew', text.menuCrew],
        ['pace', text.menuPaceRations], ['hunt', hunting.menuLabel], ['rest', text.menuRest], ['map', text.menuMap],
    ];
    const icons = { continue: 17, town: 12, explore: 21, supplies: 1, crew: 19, pace: 18, hunt: 4, rest: 16, map: 15 };
    const town = atTown(state);
    const sight = atSight(state);

    // Still in town (not set out yet): its shops are still open
    if (town >= 0) options.splice(1, 0, ['town', fill(text.menuTown, { name: landmarks[town].name })]);

    // Stopped at a sight: it can be looked around once, and camping there the first night
    // may bring something of its own
    if (sight >= 0) {
        const name = landmarks[sight].name;

        if (!state.explored?.[name] && pickEvent(state, name, 'explore') >= 0) {
            options.splice(1, 0, ['explore', fill(text.menuExplore, { name })]);
        }
        if (!state.camped?.[name] && pickEvent(state, name, 'camp') >= 0) {
            options.find((option) => option[0] === 'rest')[1] = fill(text.menuRestAt, { name });
        }
    }
    const html = `<header class="panel-head"><h1>${escapeHtml(dateText(state.day))}</h1>` +
        `<div class="caps">Mile ${state.miles} of ${trailLength}</div></header>` +
        `<div class="panel-body split"><div class="status-column"><canvas class="route-strip" width="360" height="30"></canvas>` +
        `${statusHtml(state, false)}</div><div class="options">` +
        (message ? `<p class="message">${escapeHtml(message)}</p>` : '') +
        options.map(([action, label]) => `<button type="button" class="option has-icon" data-action="${action}">${ui.optionIcon(icons[action])}` +
            `<span class="option-label">${escapeHtml(label)}</span></button>`).join('') +
        '</div></div>';

    return ui.screen(html, (element, done) => {
        drawRoute(element.querySelector('.route-strip'), state);
        ui.drawOptionIcons(element);
        element.querySelectorAll('.option').forEach((button) => button.addEventListener('click', () => {
            audio.play('select');
            done(button.dataset.action);
        }));
    });
}

async function suppliesScreen(state) {
    // Each with its Pip-Boy icon (frames of pip_items.png)
    const rows = [
        ['Crew', `${crew.living(state)} of ${crew.count}`, 19], ['Caps', state.caps, 12], ['Food', `${state.food} lb`, 1],
        ['Water', `${state.water} bottles`, 2], ['Brahmin', state.brahmin, 0], ['Wagon', `${state.wagon}%`, 17],
        ['Spare parts', state.parts, 3], ['Ammo', state.ammo, 4], ['Stimpaks', state.stimpaks, 5], ['RadAway', state.radaway, 6],
        ['Cargo', `${cargoUsed(state)} of ${cargoCapacity(state)} crates`, 9],
        ['Crew health', crew.healthWord(crew.averageHealth(state)), 8],
    ];
    const html = `<header class="panel-head"><h1>${escapeHtml(text.suppliesHeading)}</h1><button class="back" data-back type="button">Back</button></header>` +
        `<div class="panel-body"><dl class="status columns">${rows.map(([label, value, icon]) =>
            `<div><dt>${ui.optionIcon(icon)}${label}</dt><dd>${escapeHtml(value)}</dd></div>`).join('')}</dl></div>`;
    await ui.screen(html, (element) => ui.drawOptionIcons(element), { back: () => null });
}

// Everyone's health, and treating them with medicine. Laid out like the Pip-Boy's STATS
// page: the crew listed on the left, and whoever's picked in full on the right.
async function crewScreen(state) {
    let message = '';
    let picked = 0;

    await ui.screen('', (element, done) => {
        const bar = (value, max, kind = '') =>
            `<span class="pip-bar ${kind}"><span style="width:${Math.round(Math.min(value / max, 1) * 100)}%"></span></span>`;

        const draw = () => {
            const rows = crew.members.map((info, index) => {
                const member = state.crew[index];
                const conditions = member.alive ? crew.conditions(member) : [];
                return `<li><button type="button" class="crew-row${index === picked ? ' current' : ''}${member.alive ? '' : ' dead'}" data-pick="${index}">` +
                    `<canvas class="portrait" width="56" height="56" data-index="${index}"></canvas>` +
                    `<span class="crew-row-info"><span class="crew-row-name">${escapeHtml(info.name)}</span>` +
                    (member.alive ? bar(member.health, rules.maxHealth, member.health < rules.healthPoor ? 'low' : '') : `<span class="dim">${escapeHtml(text.crewDead)}</span>`) +
                    `</span>${conditions.length ? '<span class="crew-flag">!</span>' : ''}</button></li>`;
            }).join('');

            const info = crew.members[picked];
            const member = state.crew[picked];
            const conditions = member.alive ? (crew.conditions(member).join(', ') || crewData.healthy) : text.crewDead;
            const special = info.special.map((value, stat) =>
                `<div class="special-row"><span class="special-letter">${crewData.specialLetters[stat]}</span>` +
                `<span class="special-name">${crewData.specialNames[stat]}</span><span class="pip-segments">${'<i class="on"></i>'.repeat(value)}${'<i></i>'.repeat(10 - value)}</span><span class="special-value">${value}</span></div>`).join('');

            element.innerHTML = `<header class="panel-head"><h1>${escapeHtml(text.crewHeading)}</h1>` +
                `<div class="caps">Stimpaks ${state.stimpaks} · RadAway ${state.radaway}</div>` +
                '<button class="back" data-back type="button">Back</button></header>' +
                '<div class="panel-body crew-body">' +
                `<ul class="crew-list">${rows}</ul>` +
                `<section class="crew-card${member.alive ? '' : ' dead'}">` +
                `<div class="crew-card-top"><canvas class="portrait big" width="56" height="56" data-index="${picked}"></canvas>` +
                `<div class="crew-card-words"><div class="crew-card-name">${escapeHtml(info.name)} <span class="dim">${member.alive ? crew.healthWord(member.health) : ''}</span></div>` +
                `<div class="crew-card-about">${escapeHtml(info.description)}</div>` +
                `<div class="crew-card-status${member.alive && crew.conditions(member).length ? ' warn' : ''}">${escapeHtml(conditions)}</div></div></div>` +
                (member.alive ? `<div class="crew-meters"><div><span class="dim">HP</span>${bar(member.health, rules.maxHealth, member.health < rules.healthPoor ? 'low' : '')}<span>${member.health}</span></div>` +
                    `<div><span class="dim">RAD</span>${bar(member.rads, 1000, 'rads')}<span>${member.rads}</span></div></div>` : '') +
                `<div class="special-grid">${special}</div>` +
                (member.alive ? '<div class="treat"><button type="button" class="step" data-treat="stimpak">Use Stimpak</button>' +
                    '<button type="button" class="step" data-treat="radaway">Use RadAway</button></div>' : '') +
                (message ? `<p class="message">${escapeHtml(message)}</p>` : '') +
                '</section></div>';

            element.querySelectorAll('canvas.portrait').forEach((portrait) => {
                const index = Number(portrait.dataset.index);
                drawCrewPortrait(portrait.getContext('2d'), crew.portraitFrame(state, index), state.crew[index]);
            });

            element.querySelectorAll('[data-pick]').forEach((button) => button.addEventListener('click', () => {
                picked = Number(button.dataset.pick);
                message = '';
                audio.play('blip');
                draw();
                element.querySelector(`[data-pick="${picked}"]`)?.focus({ preventScroll: true });
            }));

            element.querySelectorAll('[data-treat]').forEach((button) => button.addEventListener('click', () => {
                const index = picked;
                const member = state.crew[index];
                const name = crew.members[index].name;

                if (button.dataset.treat === 'stimpak') {
                    if (member.health === rules.maxHealth && !member.injured) {
                        message = withName(text.msgStimpakNotNeeded, name);
                    } else if (state.stimpaks > 0) {
                        --state.stimpaks;
                        member.injured = false;
                        crew.changeHealth(member, crew.stimpakHeal(state), member.cause);
                        message = withName(text.msgStimpakUsed, name);
                    } else {
                        message = text.msgNoStimpaks;
                    }
                } else if (member.rads === 0) {
                    message = withName(text.msgRadawayNotNeeded, name);
                } else if (state.radaway > 0) {
                    --state.radaway;
                    member.rads = Math.max(member.rads - rules.radawayRads, 0);
                    if (member.rads < rules.radsMild) member.radWarned = false;
                    message = withName(text.msgRadawayUsed, name);
                } else {
                    message = text.msgNoRadaway;
                }

                audio.play('select');
                draw();
            }));
        };

        draw();
    }, { back: () => null });
}

// Pace and rations on one page, side by side: tap one in either column to switch to it
async function paceAndRations(state) {
    await ui.screen('', (element, done) => {
        const column = (heading, key, list) =>
            `<section class="choice-column"><h2>${escapeHtml(heading)}</h2>` +
            list.map((item, index) => `<button type="button" class="option${index === state[key] ? ' current' : ''}" data-${key}="${index}">` +
                `<span class="option-label">${escapeHtml(item.name)}</span><span class="option-description">${escapeHtml(item.description)}</span></button>`).join('') +
            '</section>';

        const draw = () => {
            element.innerHTML = `<header class="panel-head"><h1>${escapeHtml(text.menuPaceRations)}</h1>` +
                `<div class="caps">${fill(text.paceMiles, { n: rules.paces[state.pace].miles })} · ${fill(text.rationFood, { n: rules.rations[state.rations].food })}</div>` +
                '<button class="back" data-back type="button">Back</button></header>' +
                `<div class="panel-body choice-columns">${column(text.menuPace, 'pace', rules.paces)}${column(text.menuRations, 'rations', rules.rations)}</div>`;

            element.querySelectorAll('[data-pace], [data-rations]').forEach((button) => button.addEventListener('click', () => {
                if (button.dataset.pace !== undefined) state.pace = Number(button.dataset.pace);
                else state.rations = Number(button.dataset.rations);
                audio.play('select');
                draw();
            }));
        };

        draw();
    }, { back: () => null });
}

// Runs the journey until it ends one way or another
// What still has to be shown after a day on the road, kept in the save
// (the event by its title, so a save still finds it after events.txt changes)
const pendingOf = (result) => ({
    landmark: result.reachedLandmark ? result.landmark : -1, event: eventTitle(result.event), arrived: result.result === 'arrived',
});

async function trail(state) {
    let message = '';
    audio.music('long15');

    // A journey saved while an arrival or event was on screen picks up with it
    const waiting = state.pending;
    const place = waiting && waiting.landmark > 0 && waiting.landmark < landmarks.length ? waiting.landmark : -1;
    let resumed = waiting ? {
        message: '', reachedLandmark: place >= 0, landmark: place, event: eventNamed(waiting.event),
        page: waiting.page || null, result: waiting.arrived && place >= 0 ? 'arrived' : 'traveling',
    } : null;

    // A journey saved after someone died picks up with the news, and ends if it's over
    if (!resumed) {
        await announceDeaths(state);
        if (checkStatus(state) !== 'traveling') return checkStatus(state);
    }

    while (true) {
        let result = null;
        let action = null;

        if (resumed) {
            result = resumed;
            resumed = null;
        } else {
            forecast(state);                // rolled before saving, so reloading can't change the weather
            save.store(state);
            action = await trailMenu(state, message);
        }
        message = '';

        if (action === 'continue') {
            result = await travel(state);
        } else if (action === 'supplies') {
            await suppliesScreen(state);
        } else if (action === 'crew') {
            await crewScreen(state);
        } else if (action === 'pace') {
            await paceAndRations(state);
        } else if (action === 'rest') {
            const sight = atSight(state);
            result = await rest(state);

            // The first night camped at a sight, something may happen there
            const name = sight >= 0 ? landmarks[sight].name : null;

            if (name && !state.camped?.[name] && result.event < 0 && checkStatus(state) === 'traveling') {
                result.event = pickEvent(state, name, 'camp');
                if (result.event >= 0) (state.camped ||= {})[name] = true;
            }
        } else if (action === 'town') {
            const index = atTown(state);
            await town(state, index, index === 0);
            audio.music('long15');
        } else if (action === 'explore') {
            const name = landmarks[atSight(state)].name;
            const event = pickEvent(state, name, 'explore');
            (state.explored ||= {})[name] = true;
            if (event >= 0) result = { message: '', reachedLandmark: false, event, result: 'traveling' };
        } else if (action === 'map') {
            await showMap(state);
        } else if (action === 'hunt') {
            if (canHunt(state)) {
                const weather = startDay(state);
                if (checkStatus(state) === 'traveling') await hunt(state, stage, canvas, hud);
                result = advanceDay(state, true);

                if (result.message === text.msgRested) result.message = weather.message;
            } else {
                message = hunting.noAmmo;
            }
        }

        if (!result) continue;

        message = result.message;
        await announceDeaths(state);

        if (result.reachedLandmark) {
            const place = landmarks[result.landmark];

            if (result.result === 'arrived') {
                audio.music(null);
                audio.play('victory');
            } else {
                audio.play('arrive');
            }

            await ui.pages(place.name, place.arrival, [], { place: place.art });

            if (place.town && result.result !== 'arrived') {
                await town(state, result.landmark, false);
                audio.music('long15');
            }
        }

        const battle = (name) => fight(state, stage, canvas, hud, name);

        if (result.page) {
            // An event that was already decided when the journey was saved: how it came out,
            // and the fight it led to, if it hadn't been fought
            await ui.pages(result.page.title, result.page.body, result.page.lines);
            if (result.page.fight && checkStatus(state) === 'traveling') await battle(result.page.fight);
            await announceDeaths(state);
        } else if (result.event >= 0) {
            // Once it's decided it's saved, so reloading can't roll it again
            await runEvent(ui, audio, state, result.event, battle, (page) => {
                state.pending = { landmark: -1, event: null, arrived: false, page };
                save.store(state);
            });
            await announceDeaths(state);
        }

        delete state.pending;
        const status = result.result === 'arrived' ? 'arrived' : checkStatus(state);

        if (status !== 'traveling') return status;
    }
}

// ---- Endings ------------------------------------------------------------------------------

const GRAVE_PICTURE = 13;             // in pip_items.png

// Journey's end: the caravan stands under the Strip at night while fireworks go up over
// the city, until a tap (or a few seconds pass)
async function celebration(state) {
    await ui.fadeOut();
    ui.hidePanel();
    const scene = new Scene(canvas, hud, state, { stopped: true });
    scene.arrive(landmarks[landmarks.length - 1]);
    scene.discover(landmarks[landmarks.length - 1].name, text.journeyEndNote);
    const context = scene.context;
    const colors = [[255, 200, 90], [255, 110, 150], [120, 220, 255], [190, 255, 140], [255, 240, 220]];
    const shells = [];
    let wait = 0.2;
    let time = 0;
    tapped = false;
    ui.fadeIn();

    await animate((seconds) => {
        time += seconds;
        wait -= seconds;

        // A new shell goes up now and then: it climbs, bursts into a ring of sparks,
        // and the sparks fall and fade
        if (wait <= 0) {
            wait = 0.25 + Math.random() * 0.45;
            shells.push({ x: 140 + Math.random() * 240, y: 118, top: 16 + Math.random() * 36, time: 0, size: 26 + Math.random() * 16,
                color: colors[Math.floor(Math.random() * colors.length)], burst: null });
            audio.play('click');
        }

        scene.update(seconds, 0.88);
        scene.render();
        context.save();
        context.setTransform(SCALE, 0, 0, SCALE, 0, 0);
        context.globalCompositeOperation = 'lighter';
        for (const shell of shells) {
            shell.time += seconds;
            if (shell.burst === null) {
                shell.y -= 130 * seconds;
                context.fillStyle = 'rgba(255, 230, 180, 0.9)';
                context.fillRect(shell.x, shell.y, 0.75, 2);
                if (shell.y <= shell.top) {
                    shell.burst = 0;
                    audio.play('gunshot');
                }
                continue;
            }
            shell.burst += seconds;
            const age = shell.burst;
            const fade = Math.max(1 - age / 1.6, 0);
            const [r, g, b] = shell.color;
            const glow = context.createRadialGradient(shell.x, shell.y, 0, shell.x, shell.y, shell.size * 1.6);
            glow.addColorStop(0, `rgba(${r}, ${g}, ${b}, ${0.4 * Math.max(1 - age * 1.5, 0)})`);
            glow.addColorStop(1, `rgba(${r}, ${g}, ${b}, 0)`);
            context.fillStyle = glow;
            context.fillRect(shell.x - shell.size * 1.6, shell.y - shell.size * 1.6, shell.size * 3.2, shell.size * 3.2);
            for (let spark = 0; spark < 24; ++spark) {
                const angle = spark / 24 * Math.PI * 2;
                const reach = shell.size * (1 - Math.exp(-age * 3));
                const x = shell.x + Math.cos(angle) * reach;
                const y = shell.y + Math.sin(angle) * reach + age * age * 9;
                context.fillStyle = `rgba(${r}, ${g}, ${b}, ${fade})`;
                context.fillRect(x - 0.5, y - 0.5, 1.5, 1.5);
                // A trail behind each spark
                context.fillStyle = `rgba(${r}, ${g}, ${b}, ${fade * 0.45})`;
                context.fillRect(x - Math.cos(angle) * 2.5, y - Math.sin(angle) * 2.5 - 0.5, 1, 1);
                context.fillStyle = `rgba(${r}, ${g}, ${b}, ${fade * 0.2})`;
                context.fillRect(x - Math.cos(angle) * 5, y - Math.sin(angle) * 5 - 1, 1, 1);
            }
        }
        context.restore();
        for (let index = shells.length - 1; index >= 0; --index) {
            if (shells[index].burst > 1.6) shells.splice(index, 1);
        }

        return time < 7 && !(tapped && time > 0.8);
    });

    await ui.fadeOut();
    scene.destroy();
}

// What became of everyone: a page for each hand who set out, the way Fallout's ending
// slides go, from what's written in data/crew.js and what the journey remembers
async function epilogues(state) {
    for (const [index, person] of crew.members.entries()) {
        if (index === 0) continue;

        const alive = state.crew[index].alive;
        let words = alive ? person.epilogue : person.epilogueDead;
        if (!words) continue;

        for (const extra of person.epilogueIf || []) {
            // (a line about someone else in the crew only shows if they made it too)
            const other = extra.with ? crew.members.findIndex((member) => member.name === extra.with) : -1;
            const together = !extra.with || (other >= 0 && state.crew[other].alive);
            const ruledOut = extra.without && state.memories[extra.without];
            if (state.memories[extra.memory] && (extra.dead ? !alive : alive) && together && !ruledOut) words += '\n\n' + extra.text;
        }

        // Beside the words, the place they ended up (if the story took them somewhere), or
        // their face on the Pip-Boy
        const somewhere = alive && person.epiloguePlace && (!person.epiloguePlaceIf || state.memories[person.epiloguePlaceIf]);
        const place = somewhere ? landmarks.find((stop) => stop.name === person.epiloguePlace) : null;
        const frame = crew.portraitFrame(state, index);
        const picture = place ? { place: place.art } : { person: person.art, dead: !alive };
        await ui.pages(person.name, withName(words, person.name), [], picture, place ? { frame, name: person.name } : null);
    }

    // And the people met along the way, for whatever the journey remembers of them
    const behind = crewData.afterword.filter((line) => state.memories[line.memory] && !(line.without && state.memories[line.without])).map((line) => line.text);
    if (behind.length) await ui.pages(crewData.afterwordHeading, behind.join('\n\n'), [], { caravan: true });
}

async function ending(state, result) {
    if (result === 'arrived') {
        await celebration(state);
        await epilogues(state);
        let survivors = 0;
        let health = 0;

        for (const member of state.crew) {
            if (member.alive) {
                survivors += rules.scorePerSurvivor;
                health += member.health * rules.scorePerHealth;
            }
        }

        // Whatever's left in the wagon sells at New Vegas prices
        const vegas = landmarks[landmarks.length - 1];
        const cargo = state.goods.reduce((total, crates, index) =>
            total + (vegas.goods && vegas.goods[index] ? crates * crew.barterSellPrice(vegas.goods[index]) : 0), 0);
        // and so do the odd finds only the Strip has buyers for
        const finds = curios.filter((find) => state.memories[find.memory]).map((find) => [`${find.name}, sold on the Strip`, find.caps]);
        const rows = [
            ['Caps', state.caps], ['Cargo sold in Vegas', cargo], ...finds, ['Crew alive', survivors], ['Crew health', health],
            ['Brahmin', state.brahmin * rules.scorePerBrahmin],
            ['Supplies left', state.parts * rules.scorePerSparePart + state.stimpaks * rules.scorePerStimpak],
            ['Speed bonus', Math.max(rules.scoreTargetDays - (state.day - 1), 0) * rules.scorePerDaySaved],
        ];
        const total = rows.reduce((sum, [, points]) => sum + points, 0);
        const html = `<header class="panel-head"><h1>${escapeHtml(text.scoreHeading)}</h1><div class="caps">${state.day - 1} days on the trail</div></header>` +
            `<div class="panel-body placed"><dl class="status score">${rows.map(([label, points]) => `<div><dt>${label}</dt><dd>${points}</dd></div>`).join('')}` +
            `<div class="total"><dt>Final score</dt><dd>${total}</dd></div></dl><canvas class="pip-picture" width="240" height="150"></canvas></div>` +
            `<footer class="panel-foot"><p class="weathered">${escapeHtml(weatherTally(state))}</p><button type="button" class="continue" data-first>${escapeHtml(text.playAgain)} ›</button></footer>`;
        await ui.screen(html, (element, done) => {
            drawPlace(element.querySelector('.pip-picture'), vegas.art);
            element.querySelector('.continue').addEventListener('click', () => done());

            // The rows count up one after another, then the total, like a Pip-Boy tallying up
            const cells = [...element.querySelectorAll('.score dd')];
            const targets = cells.map((cell) => Number(cell.textContent));
            cells.forEach((cell) => { cell.textContent = '0'; });
            let row = 0;
            let started = performance.now();
            const tick = (now) => {
                if (row >= cells.length || !cells[row].isConnected) return;
                const t = Math.min((now - started) / 350, 1);
                cells[row].textContent = String(Math.round(targets[row] * t));
                if (t >= 1) {
                    audio.play('blip');
                    ++row;
                    started = now;
                }
                requestAnimationFrame(tick);
            };
            requestAnimationFrame(tick);
        });
    } else {
        audio.music(null);
        audio.play('toll');
        const page = { died: text.died, stranded: text.stranded, noBrahmin: text.noBrahmin }[result] || text.died;
        const weathered = weatherTally(state) ? `\n\n${weatherTally(state)}` : '';
        await ui.pages(page.heading, `${page.body}\n\n${dateText(state.day - 1)}, mile ${state.miles}, on the road to New Vegas.${weathered}`, [], { item: GRAVE_PICTURE });
    }
}

// ---- The whole game ----------------------------------------------------------------------

export async function run() {
    while (true) {
        const choice = await title();
        let state = choice === true ? await save.peek() : null;

        // The crew is whoever this journey hired (or the original five, for a journey from
        // before there was a choice); a new journey starts with them until you pick
        if (state) state.hired = crew.setCrew(state.hired || crewData.defaultCrew);
        else crew.setCrew(crewData.defaultCrew);

        // A journey saved before stops were added or removed might point past the end, or
        // already be past a new one
        if (state) state.nextLandmark = Math.min(Math.max(state.nextLandmark, 1), landmarks.length - 1);
        while (state && state.nextLandmark < landmarks.length - 1 && landmarks[state.nextLandmark].mile < state.miles) {
            ++state.nextLandmark;
        }

        if (choice === 'shortcut') {
            const shortcut = shortcutCaravan();
            state = shortcut.state;
            await traits(state);
            await hire(state);
            await town(state, shortcut.index, true);
        } else if (!state) {
            state = newCaravan();
            await intro();
            await traits(state);
            await hire(state);
            await town(state, 0, true);
        }

        const result = await trail(state);

        // The journey is over, one way or another: no continuing from here (and no waiting
        // on the cloud copy before the ending)
        save.erase();
        await ending(state, result);
    }
}
