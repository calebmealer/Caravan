// Starts the game: loads the pictures and events, then runs the title screen.

import { loadImages } from './assets.js';
import { parseEvents, setEvents, EventsError } from './events.js';
import * as ui from './ui.js';
import * as game from './game.js';
import { escapeHtml } from './util.js';

const stage = document.getElementById('stage');
const canvas = document.getElementById('scene');
const hud = document.getElementById('hud');

// Scales the 432x200 stage to fit the screen; --u is the size of one game pixel
function fit() {
    const app = document.getElementById('app');
    const style = getComputedStyle(app);
    const portrait = window.matchMedia('(orientation: portrait)').matches;
    const width = app.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
    const height = app.clientHeight - (portrait ? 56 : 0);
    const scale = Math.min(width / 432, height / 200);
    stage.style.setProperty('--u', `${scale}px`);
    stage.style.width = `${432 * scale}px`;
    stage.style.height = `${200 * scale}px`;
}

window.addEventListener('resize', fit);
fit();

async function start() {
    ui.init(document.getElementById('panel'), document.getElementById('fader'));
    game.init(stage, canvas, hud);

    try {
        const [events] = await Promise.all([
            fetch('events.txt').then((response) => {
                if (!response.ok) throw new EventsError('The events file (events.txt) is missing.');
                return response.text();
            }).then(parseEvents),
            loadImages(),
        ]);
        setEvents(events);
    } catch (error) {
        document.getElementById('panel').hidden = false;
        document.getElementById('panel').innerHTML = '<header class="panel-head"><h1>Problem in the events file</h1></header>' +
            `<div class="panel-body reading"><p>${escapeHtml(error.message)}</p><p class="dim">Fix that line in events.txt and reload.</p></div>`;
        document.getElementById('fader').classList.remove('dark');
        return;
    }

    game.run();
}

start();
