// The Pip-Boy panel: menus, choices, and pages of text, all tappable.
// Arrow keys, Enter, and Escape work too, for playing on a computer.

import * as audio from './audio.js';
import { escapeHtml, paragraphs, wait } from './util.js';
import { drawPicture } from './picture.js';

let panel = null;
let fader = null;
let keyHandler = null;

export function init(panelElement, faderElement) {
    panel = panelElement;
    fader = faderElement;

    document.addEventListener('keydown', (event) => {
        if (keyHandler) keyHandler(event);
    });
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

// Shows a screen and waits for it to finish. `build` gets the panel element and
// a `done(value)` function, and wires up its own buttons.
export function screen(html, build, { back = null, className = '' } = {}) {
    showPanel();
    panel.className = 'panel ' + className;
    panel.innerHTML = html;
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

        const first = panel.querySelector('[data-first]') || panel.querySelector('button:not([disabled]):not([data-back])');

        if (first && matchMedia('(hover: hover)').matches) first.focus({ preventScroll: true });
    });
}

const heading = (title, back) =>
    `<header class="panel-head"><h1>${escapeHtml(title)}</h1>` +
    (back ? '<button class="back" data-back type="button">Back</button>' : '') + '</header>';

// An event picture: a canvas drawn once the screen is showing
const pictureHtml = (picture) => (picture ? '<canvas class="event-picture" width="400" height="120"></canvas>' : '');

function showPicture(element, picture) {
    const canvas = picture && element.querySelector('.event-picture');
    if (canvas) drawPicture(canvas, picture.name, picture.region, picture.weather);
}

// Pages of text with a Continue button. Extra lines (like "Ammo −20") show below.
// With a picture ({ name, region }), it shows above the text.
export function pages(title, body, lines = [], picture = null) {
    const summary = lines.length ? `<ul class="summary">${lines.map((line) => `<li>${escapeHtml(line)}</li>`).join('')}</ul>` : '';
    const html = heading(title) +
        `<div class="panel-body reading${picture ? ' pictured' : ''}">${pictureHtml(picture)}${paragraphs(body)}${summary}</div>` +
        '<footer class="panel-foot"><button class="continue" type="button" data-first>Continue ›</button></footer>';

    return screen(html, (element, done) => {
        showPicture(element, picture);
        element.querySelector('.continue').addEventListener('click', () => {
            audio.play('blip');
            done();
        });
    });
}

// A list of options. Each option: { label, description, disabled, note }.
// With `text`, the text sits on the left and the options on the right.
// Returns the chosen index, or -1 if the player backs out (when `back` is set).
export function choose({ heading: title, text = '', prompt = '', options, back = false, selected = -1, picture = null }) {
    const list = options.map((option, index) =>
        `<button class="option${index === selected ? ' current' : ''}" type="button" data-index="${index}"` +
        `${option.disabled ? ' disabled' : ''}>` +
        `<span class="option-label">${escapeHtml(option.label)}</span>` +
        (option.description ? `<span class="option-description">${escapeHtml(option.description)}</span>` : '') +
        (option.note ? `<span class="option-note">${escapeHtml(option.note)}</span>` : '') +
        '</button>').join('');

    const body = text ?
        `<div class="panel-body split"><div class="reading">${pictureHtml(picture)}${paragraphs(text)}</div>` +
        `<div class="options">${prompt ? `<p class="prompt">${escapeHtml(prompt)}</p>` : ''}${list}</div></div>` :
        `<div class="panel-body"><div class="options wide">${list}</div></div>`;

    return screen(heading(title, back) + body, (element, done) => {
        showPicture(element, picture);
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
