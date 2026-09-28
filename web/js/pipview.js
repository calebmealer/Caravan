// Pictures on the Pip-Boy screen: the game's own art, redrawn in the screen's one color,
// the way the Pip-Boy shows a place or an item. Used beside town menus and on arrival pages.

import { drawFrame, images } from './assets.js';
import { LANDMARK_HD } from './scene.js';

// New Vegas has no landmark picture of its own; the Strip skyline stands in
const PICTURES = { ...Object.fromEntries(Object.entries(LANDMARK_HD).map(([art, hd]) => [art, hd.name])), 7: 'vegas_skyline' };

// The screen colors, from dark to bright: [red, green, blue] at each step
const RAMPS = {
    green: [[4, 14, 8], [12, 58, 28], [26, 120, 56], [48, 196, 92], [96, 255, 140], [190, 255, 210]],
    amber: [[14, 9, 3], [64, 38, 10], [130, 80, 22], [200, 128, 40], [255, 182, 66], [255, 226, 170]],
};

// The part of a picture that has anything drawn in it, worked out once per picture
const boxes = new Map();

function trimmed(image) {
    if (boxes.has(image)) return boxes.get(image);

    const canvas = document.createElement('canvas');
    canvas.width = image.naturalWidth;
    canvas.height = image.naturalHeight;
    const context = canvas.getContext('2d');
    context.drawImage(image, 0, 0);
    const data = context.getImageData(0, 0, canvas.width, canvas.height).data;
    let left = canvas.width, right = 0, top = canvas.height, bottom = 0;

    for (let y = 0; y < canvas.height; ++y) {
        for (let x = 0; x < canvas.width; ++x) {
            if (data[(y * canvas.width + x) * 4 + 3] > 40) {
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
    const context = canvas.getContext('2d');
    const { width, height } = canvas;
    const colors = RAMPS[ramp];
    const image = images[PICTURES[art]];
    const ground = Math.round(height * 0.84);

    context.clearRect(0, 0, width, height);

    // The picture, trimmed to what's drawn in it, as big as fits, standing on the ground line
    if (image?.complete && image.naturalWidth) {
        const box = trimmed(image);
        const scale = Math.min((ground - height * 0.06) / box.height, width * 0.9 / box.width);
        const drawWidth = Math.round(box.width * scale);
        const drawHeight = Math.round(box.height * scale);
        context.imageSmoothingEnabled = true;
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
                color = colors[step];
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
