// The map of the route, like the Pip-Boy's world map in Fallout 3 and New Vegas: the land
// in amber relief (painted by tools/make_map_art.py), a pictogram at every location
// (outlined until you've been there, filled after), the trail you've come by, the road
// ahead, a quest marker over the next stop, and an arrow for the caravan. Tap a location
// for its details.

import { map } from '../data/map_route.js';
import { landmarks } from '../data/trail.js';
import * as text from '../data/text.js';
import { images } from './assets.js';
import { milesToNextLandmark, trailLength } from './caravan.js';
import { dateText } from './calendar.js';
import * as audio from './audio.js';
import * as ui from './ui.js';
import { escapeHtml, fill } from './util.js';

const ZOOM = 4;                         // canvas pixels per map unit
const PIXEL = 5;                        // canvas pixels per icon pixel
const AMBER = 'rgb(255, 182, 66)';
const BRIGHT = 'rgb(255, 226, 160)';
const DIM = 'rgba(255, 190, 90, 0.9)';
const DARK = 'rgba(12, 7, 2, 0.92)';
const FONT = 'VT323, ui-monospace, monospace';

// The location pictograms, New Vegas style, as little bitmaps
const ICONS = {
    farms: [          // a settlement
        '....#....',
        '...###...',
        '..#####..',
        '.#######.',
        '..#####..',
        '..##.##..',
        '..##.##..',
    ],
    ruins: [          // a ruined city
        '.#.......',
        '.#..#....',
        '.##.#..#.',
        '.##.##.#.',
        '#####.##.',
        '#########',
        '#########',
    ],
    walls: [          // a walled town
        '#.#.#.#.#',
        '#########',
        '##.....##',
        '##.###.##',
        '##.###.##',
        '##.....##',
        '#########',
    ],
    thermometer: [    // a monument
        '....#....',
        '...###...',
        '...#.#...',
        '...#.#...',
        '...#.#...',
        '..#####..',
        '.#######.',
    ],
    statues: [        // two figures shaking hands
        '.#.....#.',
        '###...###',
        '.#######.',
        '.#.....#.',
        '.#.....#.',
        '.#.....#.',
        '###...###',
    ],
    dinosaur: [
        '......##.',
        '......###',
        '......#..',
        '.....##..',
        '#..####..',
        '.######..',
        '..#..#...',
    ],
    coaster: [
        '..###....',
        '.#...#...',
        '#.....#.#',
        '#......#.',
        '#########',
        '#.#.#.#.#',
        '#########',
    ],
    village: [
        '...###...',
        '..#####..',
        '.#######.',
        '#########',
        '.#.....#.',
        '.#.##..#.',
        '.#.##..#.',
    ],
    quarry: [         // a mine
        '..#####..',
        '.#.....#.',
        '#..###..#',
        '#.#...#.#',
        '#.#...#.#',
        '#.#...#.#',
        '#########',
    ],
    strip: [          // the Strip, the Lucky 38 over it
        '....#....',
        '...###...',
        '....#....',
        '.#..#..#.',
        '.##.#.##.',
        '#########',
        '#########',
    ],
};

// The stops that are on the map, with their miles, in trail order
function stopsOnMap() {
    return landmarks.map((landmark) => {
        const stop = map.stops.find((spot) => spot.name === landmark.name);
        return stop ? { ...stop, mile: landmark.mile, town: landmark.town } : null;
    }).filter(Boolean);
}

// The road's points from one index to another, and how far along each one is
function stretch(from, to) {
    const points = map.road.slice(from, to + 1);
    const along = [0];

    for (let i = 1; i < points.length; ++i) {
        along.push(along[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
    }

    return { points, along };
}

// Where the caravan is on the road: the point, which way the road runs there, and how many
// road points it has passed
function caravanAt(miles, stops) {
    let before = stops[0];
    let after = stops[stops.length - 1];

    for (let i = 0; i < stops.length - 1; ++i) {
        if (miles >= stops[i].mile && miles <= stops[i + 1].mile) {
            [before, after] = [stops[i], stops[i + 1]];
            break;
        }
    }

    const fraction = after.mile > before.mile ? (miles - before.mile) / (after.mile - before.mile) : 0;
    const { points, along } = stretch(before.road, after.road);
    const goal = fraction * along[along.length - 1];
    let i = 1;

    while (i < along.length - 1 && along[i] < goal) ++i;

    const span = along[i] - along[i - 1] || 1;
    const t = Math.min(Math.max((goal - along[i - 1]) / span, 0), 1);
    const [x0, y0] = points[Math.max(i - 1, 0)];
    const [x1, y1] = points[i] || points[i - 1];
    // Heading: along the road, toward the next stop
    const ahead = map.road[Math.min(before.road + i + 2, map.road.length - 1)];
    const heading = Math.atan2(ahead[1] - y0, ahead[0] - x0) || 0;
    return { x: x0 + (x1 - x0) * t, y: y0 + (y1 - y0) * t, passed: before.road + i - 1, heading };
}

// A pictogram, filled or (for somewhere not yet visited) outlined
function icon(context, kind, x, y, filled, color) {
    const rows = ICONS[kind] || ICONS.farms;
    const width = rows[0].length;
    const left = Math.round(x - width * PIXEL / 2);
    const top = Math.round(y - rows.length * PIXEL - 8);
    const on = (cx, cy) => cy >= 0 && cy < rows.length && cx >= 0 && cx < width && rows[cy][cx] === '#';

    // A dark edge first, so it reads over the relief
    context.fillStyle = DARK;
    rows.forEach((row, cy) => [...row].forEach((cell, cx) => {
        if (cell === '#') context.fillRect(left + cx * PIXEL - 2, top + cy * PIXEL - 2, PIXEL + 4, PIXEL + 4);
    }));

    context.fillStyle = color;
    rows.forEach((row, cy) => [...row].forEach((cell, cx) => {
        if (cell !== '#') return;
        const edge = !on(cx - 1, cy) || !on(cx + 1, cy) || !on(cx, cy - 1) || !on(cx, cy + 1);
        if (filled || edge) context.fillRect(left + cx * PIXEL, top + cy * PIXEL, PIXEL, PIXEL);
    }));
    return { left, top, width: width * PIXEL, height: rows.length * PIXEL };
}

function textWithEdge(context, words, x, y, color) {
    context.lineJoin = 'round';
    context.lineWidth = 8;
    context.strokeStyle = DARK;
    context.strokeText(words, x, y);
    context.fillStyle = color;
    context.fillText(words, x, y);
}

function label(context, words, x, y, side, highlight) {
    context.font = `${highlight ? 28 : 24}px ${FONT}`;
    context.textBaseline = 'middle';
    const width = context.measureText(words).width;
    const gap = 16;
    const spots = {
        above: [x - width / 2, y - 60],
        below: [x - width / 2, y + gap + 6],
        left: [x - gap - width, y - 4],
        right: [x + gap, y - 4],
    };
    let [left, top] = spots[side] || spots.above;
    left = Math.min(Math.max(left, 12), map.width * ZOOM - width - 12);
    top = Math.min(Math.max(top, 16), map.height * ZOOM - 16);
    textWithEdge(context, words, left, top, highlight ? BRIGHT : DIM);
}

// Selection brackets round a location, like the Pip-Boy's cursor
function brackets(context, box) {
    const pad = 6;
    const [x0, y0, x1, y1] = [box.left - pad, box.top - pad, box.left + box.width + pad, box.top + box.height + pad];
    const arm = 8;
    context.strokeStyle = BRIGHT;
    context.lineWidth = 3;
    context.beginPath();
    for (const [x, y, dx, dy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]) {
        context.moveTo(x + dx * arm, y);
        context.lineTo(x, y);
        context.lineTo(x, y + dy * arm);
    }
    context.stroke();
}

// Draws the map onto a canvas (map.width x map.height, times ZOOM). `selected` is the name
// of a location tapped on, to show its details.
export function drawMap(canvas, state, selected = null) {
    const context = canvas.getContext('2d');
    const width = map.width * ZOOM;
    const height = map.height * ZOOM;
    context.clearRect(0, 0, width, height);
    context.imageSmoothingEnabled = false;

    if (images.map?.complete) context.drawImage(images.map, 0, 0, width, height);

    const stops = stopsOnMap();
    const here = caravanAt(state.miles, stops);
    const road = map.road.map(([x, y]) => [x * ZOOM, y * ZOOM]);

    // Region names spread across the land, faint
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.font = `30px ${FONT}`;
    for (const region of map.regions) {
        const words = region.name.split('').join(' ');
        if (region.vertical) {
            context.save();
            context.translate(region.x * ZOOM, region.y * ZOOM + 120);
            context.rotate(-Math.PI / 2);
            textWithEdge(context, words, 0, 0, 'rgba(255, 182, 66, 0.4)');
            context.restore();
        } else {
            textWithEdge(context, words, region.x * ZOOM, region.y * ZOOM, 'rgba(255, 182, 66, 0.45)');
        }
    }
    context.textAlign = 'left';

    // The road ahead as a dotted path, the way you've come as a glowing line
    for (let i = here.passed + 2; i < road.length; i += 4) {
        context.fillStyle = DARK;
        context.fillRect(road[i][0] - 4, road[i][1] - 4, 8, 8);
        context.fillStyle = BRIGHT;
        context.fillRect(road[i][0] - 2, road[i][1] - 2, 4, 4);
    }
    const trail = [...road.slice(0, here.passed + 1), [here.x * ZOOM, here.y * ZOOM]];
    context.save();
    context.lineCap = 'round';
    context.lineJoin = 'round';
    context.shadowColor = 'rgba(255, 170, 60, 0.9)';
    context.shadowBlur = 10;
    context.strokeStyle = BRIGHT;
    context.lineWidth = 5;
    context.beginPath();
    trail.forEach(([x, y], i) => (i ? context.lineTo(x, y) : context.moveTo(x, y)));
    context.stroke();
    context.restore();

    // Locations: filled once visited, outlined until then
    const next = landmarks[state.nextLandmark]?.name;
    const boxes = {};
    stops.forEach((stop) => {
        const reached = state.miles >= stop.mile;
        boxes[stop.name] = icon(context, stop.icon, stop.x * ZOOM, stop.y * ZOOM, reached, reached ? AMBER : BRIGHT);
    });
    stops.forEach((stop) => label(context, stop.name, stop.x * ZOOM, stop.y * ZOOM, stop.label, stop.name === next || stop.name === selected));

    // The quest marker over the next stop
    const target = stops.find((stop) => stop.name === next);
    if (target && state.miles < target.mile) {
        const box = boxes[target.name];
        const x = box.left + box.width / 2;
        const y = box.top - 10;
        context.fillStyle = BRIGHT;
        context.strokeStyle = DARK;
        context.lineWidth = 4;
        context.beginPath();
        context.moveTo(x, y);
        context.lineTo(x - 11, y - 14);
        context.lineTo(x - 4, y - 14);
        context.lineTo(x, y - 7);
        context.lineTo(x + 4, y - 14);
        context.lineTo(x + 11, y - 14);
        context.closePath();
        context.stroke();
        context.fill();
    }

    // The caravan: the Pip-Boy's arrow, pointing along the road
    context.save();
    context.translate(here.x * ZOOM, here.y * ZOOM);
    context.rotate(here.heading);
    context.beginPath();
    context.moveTo(16, 0);
    context.lineTo(-11, -11);
    context.lineTo(-5, 0);
    context.lineTo(-11, 11);
    context.closePath();
    context.lineWidth = 5;
    context.strokeStyle = DARK;
    context.stroke();
    context.fillStyle = BRIGHT;
    context.shadowColor = 'rgba(255, 200, 100, 0.9)';
    context.shadowBlur = 12;
    context.fill();
    context.restore();

    // The details of a location tapped on
    const chosen = stops.find((stop) => stop.name === selected);
    if (chosen) {
        brackets(context, boxes[chosen.name]);
        const lines = [chosen.name.toUpperCase(), chosen.town ? text.mapTown : text.mapSight];
        const away = chosen.mile - state.miles;
        lines.push(away > 0 ? fill(text.mapAhead, { n: away }) : away === 0 ? text.mapHere : text.mapBehind);
        const line = 34;
        context.font = `32px ${FONT}`;
        const boxWidth = Math.max(...lines.map((words) => context.measureText(words).width)) + 36;
        const boxX = 18;
        const boxY = height - 18 - lines.length * line - 20;
        context.fillStyle = DARK;
        context.fillRect(boxX, boxY, boxWidth, lines.length * line + 20);
        context.strokeStyle = AMBER;
        context.lineWidth = 3;
        context.strokeRect(boxX + 2, boxY + 2, boxWidth - 4, lines.length * line + 16);
        context.textBaseline = 'middle';
        lines.forEach((words, i) => {
            context.fillStyle = i ? AMBER : BRIGHT;
            context.fillText(words, boxX + 18, boxY + 10 + line / 2 + i * line);
        });
    }

    // The screen itself: scanlines and a darkened edge
    context.fillStyle = 'rgba(0, 0, 0, 0.16)';
    for (let y = 0; y < height; y += 4) context.fillRect(0, y, width, 2);
    const vignette = context.createRadialGradient(width / 2, height / 2, height * 0.45, width / 2, height / 2, width * 0.62);
    vignette.addColorStop(0, 'rgba(0, 0, 0, 0)');
    vignette.addColorStop(1, 'rgba(0, 0, 0, 0.55)');
    context.fillStyle = vignette;
    context.fillRect(0, 0, width, height);

    return { stops, boxes };
}

// Where the caravan is, in words
function whereText(state) {
    const next = landmarks[state.nextLandmark];
    const miles = milesToNextLandmark(state);
    return fill(miles > 0 ? text.mapWhere : text.mapWhereAt, { miles: state.miles, total: trailLength, name: next.name, n: miles });
}

// The map screen, from the trail menu or a town: the Pip-Boy in New Vegas amber
export async function showMap(state) {
    const html = `<header class="panel-head"><h1>${escapeHtml(text.mapHeading)}</h1>` +
        `<div class="map-readout">${escapeHtml(dateText(state.day))} · ${escapeHtml(text.hudDay.replace('{n}', state.day))}</div>` +
        '<button class="back" data-back type="button">Back</button></header>' +
        `<div class="panel-body map-body"><canvas class="route-map" width="${map.width * ZOOM}" height="${map.height * ZOOM}"></canvas>` +
        `<p class="map-caption">${escapeHtml(whereText(state))}</p></div>`;

    await ui.screen(html, (element) => {
        const canvas = element.querySelector('.route-map');
        let selected = null;
        let layout = drawMap(canvas, state, selected);
        // Draw again once the lettering's font has loaded, if it wasn't already
        document.fonts?.ready.then(() => { layout = drawMap(canvas, state, selected); });

        // Tap a location for its details; tap it again, or elsewhere, to let go
        canvas.addEventListener('pointerdown', (event) => {
            const rect = canvas.getBoundingClientRect();
            const x = (event.clientX - rect.left) * canvas.width / rect.width;
            const y = (event.clientY - rect.top) * canvas.height / rect.height;
            let best = null;
            let bestDistance = 70;
            for (const stop of layout.stops) {
                const box = layout.boxes[stop.name];
                const distance = Math.hypot(box.left + box.width / 2 - x, box.top + box.height / 2 - y);
                if (distance < bestDistance) [best, bestDistance] = [stop.name, distance];
            }
            selected = best === selected ? null : best;
            audio.play('blip');
            layout = drawMap(canvas, state, selected);
        });
    }, { back: () => null, className: 'pipboy-amber' });
}
