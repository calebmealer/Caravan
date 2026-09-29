// Pictures on the Pip-Boy screen: the game's own art, redrawn in the screen's one color,
// the way the Pip-Boy shows a place or an item. Used beside town menus and on arrival pages.

import { drawFrame, images } from './assets.js';
import { LANDMARK_HD } from './scene.js';
import { landmarks } from '../data/trail.js';
import * as crew from './crew.js';

// New Vegas has no landmark picture of its own; the Strip skyline stands in
const PICTURES = { ...Object.fromEntries(Object.entries(LANDMARK_HD).map(([art, hd]) => [art, hd.name])), 7: 'vegas_skyline' };

// The screen colors, from dark to bright: [red, green, blue] at each step
const RAMPS = {
    green: [[4, 14, 8], [12, 58, 28], [26, 120, 56], [48, 196, 92], [96, 255, 140], [190, 255, 210]],
    amber: [[14, 9, 3], [64, 38, 10], [130, 80, 22], [200, 128, 40], [255, 182, 66], [255, 226, 170]],
};

// The part of a picture that has anything drawn in it, worked out once per picture
const boxes = new Map();

export function trimmed(image) {
    if (boxes.has(image)) return boxes.get(image);

    const canvas = document.createElement('canvas');
    canvas.width = image.naturalWidth || image.width;
    canvas.height = image.naturalHeight || image.height;
    const context = canvas.getContext('2d');
    context.drawImage(image, 0, 0);
    const data = context.getImageData(0, 0, canvas.width, canvas.height).data;
    let left = canvas.width, right = 0, top = canvas.height, bottom = 0;

    for (let y = 0; y < canvas.height; ++y) {
        for (let x = 0; x < canvas.width; ++x) {
            if (data[(y * canvas.width + x) * 4 + 3] > 200) {           // solid parts only, not smoke or glow
                left = Math.min(left, x); right = Math.max(right, x);
                top = Math.min(top, y); bottom = Math.max(bottom, y);
            }
        }
    }

    const box = right >= left ? { x: left, y: top, width: right - left + 1, height: bottom - top + 1 } :
        { x: 0, y: 0, width: canvas.width, height: canvas.height };
    boxes.set(image, box);
    return box;
}

// Draws a landmark (by its art number in trail.js) onto the canvas, standing on a
// horizon line under a sky of faint grid dots
export function drawPlace(canvas, art, ramp = 'green') {
    const image = images[PICTURES[art]];
    drawPip(canvas, image?.complete && image.naturalWidth ? image : null, ramp);
}

// The caravan itself: the wagon, the brahmin pulling it, and three of the crew walking
// beside it, drawn from the game's sprites
export function drawCaravan(canvas, ramp = 'green') {
    const walker = (place) => crew.members[place].art * 11;
    const parts = [['crew_hd', 32, 64, walker(0), 0, 16], ['crew_hd', 32, 64, walker(1), 26, 16], ['wagon_hd', 144, 80, 0, 48, 0],
        ['brahmin_hd', 80, 64, 0, 176, 16], ['brahmin_hd', 80, 64, 8, 232, 16], ['crew_hd', 32, 64, walker(4), 300, 16]];
    if (parts.some(([name]) => !images[name]?.complete)) return drawPip(canvas, null, ramp);

    const source = document.createElement('canvas');
    source.width = 336;
    source.height = 80;
    const context = source.getContext('2d');
    for (const [name, width, height, frame, x, y] of parts) {
        context.drawImage(images[name], 0, frame * height, width, height, x, y, width, height);
    }
    drawPip(canvas, source, ramp);
}

// Someone's portrait (a frame of portraits_hd.png), in the screen's color, for the ending.
// Someone who died on the trail is drawn faded, like an old photo, with a grave marker beside them.
export function drawPortrait(canvas, frame, ramp = 'green', dead = false) {
    const image = images.portraits_hd;
    if (!image?.complete) return drawPip(canvas, null, ramp);

    const source = document.createElement('canvas');
    source.width = 56;
    source.height = 56;
    source.getContext('2d').drawImage(image, 0, frame * 56, 56, 56, 0, 0, 56, 56);
    drawPip(canvas, source, ramp, false, dead);

    if (dead && images.pip_items?.complete) {
        const context = canvas.getContext('2d');
        context.imageSmoothingEnabled = false;
        drawFrame(context, 'pip_items', 64, 64, 13, canvas.width - 70, Math.round(canvas.height * 0.84) - 58);
    }
}

// Draws a picture (an image or canvas, trimmed to what's drawn in it) as big as fits,
// standing on the ground line, then turns everything into the screen's color
function drawPip(canvas, image, ramp, smooth = true, faded = false) {
    const context = canvas.getContext('2d');
    const { width, height } = canvas;
    const colors = RAMPS[ramp];
    const ground = Math.round(height * 0.84);

    context.clearRect(0, 0, width, height);

    if (image) {
        const box = trimmed(image);
        const scale = Math.min((ground - height * 0.06) / box.height, width * 0.9 / box.width);
        const drawWidth = Math.round(box.width * scale);
        const drawHeight = Math.round(box.height * scale);
        context.imageSmoothingEnabled = smooth;
        context.drawImage(image, box.x, box.y, box.width, box.height, Math.round((width - drawWidth) / 2), ground - drawHeight + 1, drawWidth, drawHeight);
    }

    // Everything into the screen's color: brightness in a few flat steps, with a bright
    // edge where the picture meets the sky, as the Pip-Boy draws its line art
    const pixels = context.getImageData(0, 0, width, height);
    const data = pixels.data;
    const solid = (x, y) => x >= 0 && y >= 0 && x < width && y < height && data[(y * width + x) * 4 + 3] > 96;
    const edge = new Uint8Array(width * height);

    for (let y = 0; y < height; ++y) {
        for (let x = 0; x < width; ++x) {
            if (solid(x, y) && (!solid(x - 1, y) || !solid(x + 1, y) || !solid(x, y - 1))) edge[y * width + x] = 1;
        }
    }

    for (let y = 0; y < height; ++y) {
        for (let x = 0; x < width; ++x) {
            const at = (y * width + x) * 4;
            let color = null;

            if (data[at + 3] > 96) {
                const light = (0.3 * data[at] + 0.59 * data[at + 1] + 0.11 * data[at + 2]) / 255;
                const step = edge[y * width + x] ? 4 : Math.min(1 + Math.floor(Math.pow(light, 0.8) * 4.2), 4);
                // Faded: a step dimmer, the darkest parts dropped out every other pixel, like a worn photo
                color = faded ? ((x + y) % 2 && step < 3 && !edge[y * width + x] ? null : colors[Math.max(step - 1, 1)]) : colors[step];
            } else if (y === ground || y === ground + 1) {
                color = colors[3];                                 // the horizon
            } else if (y > ground && (x + y * 3) % 9 === 0 && (y - ground) % 3 === 0) {
                color = colors[1];                                 // a little ground texture
            } else if (y < ground && x % 12 === 0 && y % 12 === 0) {
                color = colors[1];                                 // the screen's grid
            }

            if (color) {
                // Scanlines: every other row a touch darker
                const dark = y % 2 ? 0.8 : 1;
                data[at] = color[0] * dark;
                data[at + 1] = color[1] * dark;
                data[at + 2] = color[2] * dark;
                data[at + 3] = 255;
            } else {
                data[at + 3] = 0;
            }
        }
    }

    context.putImageData(pixels, 0, 0);
}

// Draws one of the Pip-Boy item pictures (pip_items.png) big, standing on a horizon line
export function drawItem(canvas, frame) {
    const context = canvas.getContext('2d');
    const { width, height } = canvas;
    const ground = Math.round(height * 0.84);
    context.clearRect(0, 0, width, height);
    context.fillStyle = 'rgb(12, 58, 28)';
    for (let y = 6; y < ground; y += 12) {
        for (let x = 6; x < width; x += 12) context.fillRect(x, y, 1, 1);
    }
    context.fillStyle = 'rgb(48, 196, 92)';
    context.fillRect(0, ground, width, 2);
    context.save();
    context.imageSmoothingEnabled = false;
    context.translate(Math.round(width / 2 - 64), ground - 128 + 6);
    context.scale(2, 2);
    drawFrame(context, 'pip_items', 64, 64, frame, 0, 0);
    context.restore();
}

// The whole road as one line across the screen: a tick at every stop (tall for towns),
// the miles covered drawn bright, and a marker where the caravan is now
export function drawRoute(canvas, state, ramp = 'green') {
    const context = canvas.getContext('2d');
    const { width, height } = canvas;
    const colors = RAMPS[ramp];
    const color = (step) => `rgb(${colors[step].join(',')})`;
    const total = landmarks[landmarks.length - 1].mile;
    const left = 6;
    const right = width - 8;
    const line = Math.round(height * 0.6);
    const at = (mile) => Math.round(left + (right - left) * mile / total);

    context.clearRect(0, 0, width, height);
    context.fillStyle = color(2);
    context.fillRect(left, line, right - left, 2);
    context.fillStyle = color(4);
    context.fillRect(left, line, at(state.miles) - left, 2);

    landmarks.forEach((place, index) => {
        const x = at(place.mile);
        const passed = place.mile <= state.miles;
        const town = place.town || index === landmarks.length - 1;
        context.fillStyle = color(passed ? 4 : index === state.nextLandmark ? 3 : 2);
        if (town) context.fillRect(x - 1, line - 5, 3, 12);
        else context.fillRect(x, line - 3, 1, 8);
    });

    // The caravan: a bright marker pointing down at the road
    const x = at(state.miles);
    context.fillStyle = color(5);
    context.beginPath();
    context.moveTo(x - 5, line - 12);
    context.lineTo(x + 5, line - 12);
    context.lineTo(x, line - 5);
    context.closePath();
    context.fill();
}
