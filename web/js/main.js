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

// While the pictures load: a RobCo terminal booting up, typing out a few lines, with a
// count of what's loaded so far
function bootScreen() {
    const boot = document.getElementById('boot');
    const lines = ['ROBCO INDUSTRIES (TM) TERMLINK PROTOCOL', 'ESTABLISHING CONNECTION TO NCR CARAVAN NETWORK...', '',
        '> LOAD CARAVAN_TRAIL.EXE'];
    let shown = '';
    let line = 0;
    let letter = 0;
    let count = '';

    const draw = () => {
        boot.textContent = shown + (count ? `\n\n${count}` : '') + '\u2588';
    };
    const timer = setInterval(() => {
        if (line >= lines.length) return;
        if (letter < lines[line].length) {
            shown += lines[line][letter++];
        } else {
            shown += '\n';
            ++line;
            letter = 0;
        }
        draw();
    }, 14);

    return {
        progress(loaded, total) {
            const width = 20;
            const filled = Math.round(loaded / total * width);
            count = `[${'#'.repeat(filled)}${'.'.repeat(width - filled)}] ${loaded}/${total}`;
            draw();
        },
        finish() {
            clearInterval(timer);
            boot.remove();
        },
    };
}

async function start() {
    ui.init(document.getElementById('panel'), document.getElementById('fader'));
    game.init(stage, canvas, hud);
    const boot = bootScreen();

    try {
        const [events] = await Promise.all([
            fetch('events.txt').then((response) => {
                if (!response.ok) throw new EventsError('The events file (events.txt) is missing.');
                return response.text();
            }).then(parseEvents),
            loadImages((loaded, total) => boot.progress(loaded, total)),
        ]);
        setEvents(events);
        boot.finish();
    } catch (error) {
        boot.finish();
        document.getElementById('panel').hidden = false;
        // A mistake in events.txt says which line; anything else is the connection
        const inEvents = error instanceof EventsError;
        document.getElementById('panel').innerHTML = `<header class="panel-head"><h1>${inEvents ? 'Problem in the events file' : 'Couldn\'t load the game'}</h1></header>` +
            `<div class="panel-body reading"><p>${escapeHtml(inEvents ? error.message : 'Something didn\'t download.')}</p>` +
            `<p class="dim">${inEvents ? 'Fix that line in events.txt and reload.' : 'Check your connection and reload the page.'}</p></div>`;
        document.getElementById('fader').classList.remove('dark');
        return;
    }

    game.run();
}

start();
