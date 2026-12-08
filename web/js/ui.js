// The Pip-Boy panel: menus, choices, and pages of text, all tappable.
// Arrow keys, Enter, and Escape work too, for playing on a computer.

import * as audio from './audio.js';
import { escapeHtml, paragraphs, wait } from './util.js';
import * as text from '../data/text.js';
import { drawPicture } from './picture.js';
import { drawFrame } from './assets.js';
import { drawCaravan, drawItem, drawPlace, drawPortrait } from './pipview.js';

let panel = null;
let fader = null;
let keyHandler = null;
let shownAt = 0;                // when the current screen came up
let watcher = null;

// A tap this soon after a screen appears was meant for the one before it
const TAP_GUARD = 250;

export function init(panelElement, faderElement) {
    panel = panelElement;
    fader = faderElement;

    document.addEventListener('keydown', (event) => {
        // A held-down Enter or Space doesn't press button after button
        if (event.repeat && (event.key === 'Enter' || event.key === ' ')) {
            event.preventDefault();
            return;
        }
        if (keyHandler) keyHandler(event);
    });

    // The second tap of a double-tap doesn't land on whatever the next screen put there
    panel.addEventListener('click', (event) => {
        if (performance.now() - shownAt < TAP_GUARD) {
            event.stopPropagation();
            event.preventDefault();
        }
    }, { capture: true });

    // Screens that redraw themselves (the store, the crew) get their scrolling looked at again
    watcher = new MutationObserver((changes) => {
        const redrawn = changes.some((change) => [...change.addedNodes].some((node) => node instanceof Element && !node.classList.contains('more-hint')));
        if (redrawn && !panel.hidden) markOverflow(panel);
    });
    watcher.observe(panel, { childList: true, subtree: true });
}

export function showPanel() {
    panel.hidden = false;
}

export function hidePanel() {
    panel.hidden = true;
    panel.innerHTML = '';
}

export async function fadeOut() {
    fader.classList.add('dark');
    await wait(220);
}

export function fadeIn() {
    fader.classList.remove('dark');
}

// Moves keyboard focus between the screen's buttons
function focusKeys(event, back) {
    const buttons = [...panel.querySelectorAll('button:not([disabled])')];
    const current = buttons.indexOf(document.activeElement);

    if (event.key === 'ArrowDown' || event.key === 'ArrowRight') {
        event.preventDefault();
        buttons[(current + 1) % buttons.length]?.focus();
        audio.play('blip');
    } else if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') {
        event.preventDefault();
        buttons[(current - 1 + buttons.length) % buttons.length]?.focus();
        audio.play('blip');
    } else if (event.key === 'Escape' && back) {
        back();
    }
}

// Anything on the screen with more to read than fits fades out at the bottom, with a
// blinking ▼ in its corner, until it's scrolled to the end, so it's clear there's more.
// It scrolls with a drag as well as the wheel: the game moves it itself, since a phone
// won't always scroll a box inside a page that's inside another page.
let marking = false;

function markOverflow(element) {
    if (marking) return;
    marking = true;
    requestAnimationFrame(() => {
        marking = false;
        element.querySelectorAll('.more-hint').forEach((hint) => hint.remove());

        for (const box of element.querySelectorAll('.panel-body, .split > *, .crew-card')) {
            if (box.scrollHeight - box.clientHeight <= 4 || getComputedStyle(box).overflowY === 'hidden') continue;

            const hint = document.createElement('div');
            hint.className = 'more-hint';
            hint.textContent = '▼ more';
            element.appendChild(hint);

            const update = () => {
                const more = box.scrollHeight - box.scrollTop - box.clientHeight > 4;
                box.classList.toggle('more', more);
                hint.hidden = !more;
                // In the words' corner: the first column of a page with a place's picture, the
                // second of an outcome with an event picture. Placed by layout, not by where
                // it is on screen, which is off while the panel's still switching on.
                const column = box.classList.contains('placed') ? box.firstElementChild :
                    box.classList.contains('pictured') ? box.lastElementChild : box;
                const right = offsetIn(column, element).left + column.offsetWidth;
                hint.style.left = `${right - hint.offsetWidth}px`;
                hint.style.top = `${offsetIn(box, element).top + box.offsetHeight - hint.offsetHeight}px`;
            };
            update();
            if (box.onMore) box.removeEventListener('scroll', box.onMore);
            box.onMore = update;
            box.addEventListener('scroll', update, { passive: true });
            dragScroll(box);
        }
    });
}

// Where an element sits inside an ancestor, by layout
function offsetIn(node, ancestor) {
    let left = 0, top = 0;
    for (; node && node !== ancestor; node = node.offsetParent) {
        left += node.offsetLeft;
        top += node.offsetTop;
    }
    return { left, top };
}

// Drag a box's contents up and down with a finger (or the mouse). A drag that goes
// further than a nudge doesn't count as a tap on whatever it started on.
function dragScroll(box) {
    if (box.dataset.drag) return;           // already set up
    box.dataset.drag = 'yes';
    let start = null;
    let draggedAt = -Infinity;
    box.style.touchAction = 'none';

    box.addEventListener('pointerdown', (event) => {
        if (event.pointerType === 'mouse' && event.button !== 0) return;
        start = { y: event.clientY, top: box.scrollTop, id: event.pointerId, dragged: false };
    });
    box.addEventListener('pointermove', (event) => {
        if (!start || event.pointerId !== start.id) return;
        // (a mouse button let go somewhere else: the drag's over)
        if (event.pointerType === 'mouse' && event.buttons === 0) { start = null; return; }
        const moved = event.clientY - start.y;
        if (!start.dragged && Math.abs(moved) < 6) return;
        start.dragged = true;
        box.scrollTop = start.top - moved;
    });
    const end = (event) => {
        if (!start || event.pointerId !== start.id) return;
        if (start.dragged) draggedAt = performance.now();
        start = null;
    };
    box.addEventListener('pointerup', end);
    box.addEventListener('pointercancel', end);
    // The click right after a drag isn't a tap on the button under the finger
    box.addEventListener('click', (event) => {
        if (performance.now() - draggedAt < 250) {
            event.stopPropagation();
            event.preventDefault();
        }
    }, { capture: true });
}

// Shows a screen and waits for it to finish. `build` gets the panel element and
// a `done(value)` function, and wires up its own buttons.
export function screen(html, build, { back = null, className = '' } = {}) {
    // Coming up over the scene, the screen switches on like an old tube; from one menu
    // to the next it just changes
    const booting = panel.hidden;
    showPanel();
    panel.className = 'panel ' + className + (booting ? ' boot' : '');
    panel.innerHTML = html;
    shownAt = performance.now();
    fadeIn();

    return new Promise((resolve) => {
        const done = (value) => {
            keyHandler = null;
            resolve(value);
        };

        const goBack = back ? () => {
            audio.play('blip');
            done(back());
        } : null;

        keyHandler = (event) => focusKeys(event, goBack);

        // Back buttons work even on screens that redraw themselves
        panel.onclick = (event) => {
            if (goBack && event.target.closest('[data-back]')) goBack();
        };

        build(panel, done);
        markOverflow(panel);

        const first = panel.querySelector('[data-first]') || panel.querySelector('button.option.current:not([disabled])') ||
            panel.querySelector('button:not([disabled]):not([data-back])');

        if (first && matchMedia('(hover: hover)').matches) first.focus({ preventScroll: true });
    });
}

const heading = (title, back, readout = '') =>
    `<header class="panel-head"><h1>${escapeHtml(title)}</h1>` +
    (readout ? `<div class="caps">${escapeHtml(readout)}</div>` : '') +
    (back ? '<button class="back" data-back type="button">Back</button>' : '') + '</header>';

// An event picture: a canvas drawn once the screen is showing. A picture with `place`
// (a landmark's art number) is that place, drawn in the Pip-Boy's own color.
const pictureHtml = (picture) => {
    if (!picture) return '';
    if (picture.place !== undefined || picture.item !== undefined || picture.caravan || picture.person !== undefined) return '<canvas class="pip-picture" width="240" height="150"></canvas>';
    return '<canvas class="event-picture" width="400" height="120"></canvas>';
};

function showPicture(element, picture) {
    const canvas = picture && element.querySelector('.event-picture, .pip-picture');
    if (!canvas) return;
    if (picture.place !== undefined) drawPlace(canvas, picture.place);
    else if (picture.item !== undefined) drawItem(canvas, picture.item);
    else if (picture.caravan) drawCaravan(canvas);
    else if (picture.person !== undefined) drawPortrait(canvas, picture.person, 'green', picture.dead);
    else drawPicture(canvas, picture.name, picture.region, picture.weather, picture.landmark, picture.subject, picture.partner);
}

// Pages of text with a Continue button. Extra lines (like "Ammo −20") show below.
// With a picture ({ name, region }), it shows above the text.
// With `who` ({ frame, name }), that crew member's portrait sits in the corner of the text,
// the way a Pip-Boy message shows who it's about.
export function pages(title, body, lines = [], picture = null, who = null) {
    const iconic = lines.some((line) => lineIcon(line) !== null);
    const summary = lines.length ? `<ul class="summary${iconic ? ' iconic' : ''}">${lines.map((line) => {
        const icon = lineIcon(line);
        return `<li${icon === null ? '' : ' class="has-icon"'}>${icon === null ? '' : optionIcon(icon)}${escapeHtml(line)}</li>`;
    }).join('')}</ul>` : '';
    const portrait = who ? `<figure class="who"><canvas width="56" height="56" data-portrait="${who.frame}"></canvas>` +
        `<figcaption>${escapeHtml(who.name)}</figcaption></figure>` : '';
    const placed = picture && (picture.place !== undefined || picture.item !== undefined || picture.caravan || picture.person !== undefined);
    const html = heading(title) +
        (placed ? `<div class="panel-body placed"><div class="reading">${portrait}${paragraphs(body)}${summary}</div>${pictureHtml(picture)}</div>` :
            picture ? `<div class="panel-body reading pictured"><div class="pictured-side">${pictureHtml(picture)}${portrait}</div>` +
                `<div class="pictured-text">${paragraphs(body)}${summary}</div></div>` :
            `<div class="panel-body reading">${portrait}${paragraphs(body)}${summary}</div>`) +
        '<footer class="panel-foot"><button class="continue" type="button" data-first>Continue ›</button></footer>';

    return screen(html, (element, done) => {
        showPicture(element, picture);
        drawOptionIcons(element);
        const face = element.querySelector('[data-portrait]');
        if (face) drawFrame(face.getContext('2d'), 'portraits_hd', 56, 56, Number(face.dataset.portrait), 0, 0);
        element.querySelector('.continue').addEventListener('click', () => {
            audio.play('blip');
            done();
        });
    });
}

// The Pip-Boy icon for a line under an event, going by what it's about: "Food +30",
// "Juno: Health −10" and so on (frames of pip_items.png). null for anything else.
const LINE_ICONS = [['food', 1], ['water', 2], ['parts', 3], ['ammo', 4], ['stimpaks', 5], ['radaway', 6], ['rads', 6],
    ['brahmin', 0], ['wagon', 17], ['miles', 18], ['caps', 12], ['health', 19]];

function lineIcon(line) {
    for (const [effect, frame] of LINE_ICONS) {
        if (line.startsWith(text.effectNames[effect] + ' ')) return frame;
    }
    if (line === text.msgWagonFixed) return 3;
    return line.includes(': ') ? 19 : null;          // something that happened to one of the crew
}

// A small Pip-Boy picture beside an option (a frame of pip_items.png), like the icons
// beside the Pip-Boy's inventory lists
export const optionIcon = (frame) => `<canvas class="option-icon" width="64" height="64" data-icon="${frame}"></canvas>`;

export function drawOptionIcons(element) {
    for (const canvas of element.querySelectorAll('canvas[data-icon]')) {
        drawFrame(canvas.getContext('2d'), 'pip_items', 64, 64, Number(canvas.dataset.icon), 0, 0);
    }
}

// A list of options. Each option: { label, description, disabled, note }.
// With `text`, the text sits on the left and the options on the right.
// Returns the chosen index, or -1 if the player backs out (when `back` is set).
// With `aside` ({ html, draw(element) }), a panel of its own sits right of the options.
export function choose({ heading: title, text = '', prompt = '', options, back = false, selected = -1, picture = null, aside = null, readout = '' }) {
    const list = options.map((option, index) =>
        `<button class="option${index === selected ? ' current' : ''}${option.icon !== undefined ? ' has-icon' : ''}" type="button" data-index="${index}"` +
        `${option.disabled ? ' disabled' : ''}>` +
        (option.icon !== undefined ? optionIcon(option.icon) : '') +
        `<span class="option-label">${escapeHtml(option.label)}</span>` +
        (option.description ? `<span class="option-description">${escapeHtml(option.description)}</span>` : '') +
        (option.note ? `<span class="option-note">${escapeHtml(option.note)}</span>` : '') +
        '</button>').join('');

    const body = text ?
        `<div class="panel-body split"><div class="reading">${pictureHtml(picture)}${paragraphs(text)}</div>` +
        `<div class="options">${prompt ? `<p class="prompt">${escapeHtml(prompt)}</p>` : ''}${list}</div></div>` :
        aside ? `<div class="panel-body menu-split"><div class="options compact">${list}</div><aside class="pip-aside">${aside.html}</aside></div>` :
        `<div class="panel-body"><div class="options wide">${list}</div></div>`;

    return screen(heading(title, back, readout) + body, (element, done) => {
        drawOptionIcons(element);
        showPicture(element, picture);
        aside?.draw?.(element);
        element.querySelectorAll('.option').forEach((button) => {
            button.addEventListener('click', () => {
                audio.play('select');
                done(Number(button.dataset.index));
            });
        });
    }, { back: back ? () => -1 : null });
}

// A short notice with an OK button
export function notice(title, message) {
    return pages(title, message);
}
