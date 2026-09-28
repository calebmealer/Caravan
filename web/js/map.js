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
const AMBER = 'rgb(255, 182, 66)';
const BRIGHT = 'rgb(255, 226, 160)';
const DIM = 'rgba(255, 190, 90, 0.9)';
const DARK = 'rgba(12, 7, 2, 0.92)';
const FONT = 'VT323, ui-monospace, monospace';

// The location icons, after the Pip-Boy's map icons in Fallout 3, New Vegas and 4: clean
// silhouettes on a 32-unit square. Each is a solid shape, and holes cut out of it (windows,
// doors, the gaps in a star's ring).
const ICON_SIZE = 32;
const ICON_SCALE = 1.9;                 // canvas pixels per icon unit

function shape(build) {
    const solid = new Path2D();
    const holes = new Path2D();
    const poly = (path, points) => {
        path.moveTo(...points[0]);
        for (const point of points.slice(1)) path.lineTo(...point);
        path.closePath();
    };
    build({
        rect: (x, y, w, h) => solid.rect(x, y, w, h),
        poly: (...points) => poly(solid, points),
        disc: (x, y, r) => { solid.moveTo(x + r, y); solid.arc(x, y, r, 0, Math.PI * 2); },
        hole: (x, y, w, h) => holes.rect(x, y, w, h),
        holePoly: (...points) => poly(holes, points),
        holeDisc: (x, y, r) => { holes.moveTo(x + r, y); holes.arc(x, y, r, 0, Math.PI * 2); },
        solid,
    });
    return { solid, holes };
}

function star(cx, cy, outer, inner) {
    return Array.from({ length: 10 }, (_, i) => {
        const angle = -Math.PI / 2 + i * Math.PI / 5;
        const r = i % 2 ? inner : outer;
        return [cx + Math.cos(angle) * r, cy + Math.sin(angle) * r];
    });
}

const ICONS = {
    // The Capitol: dome, columns and steps (Shady Sands, the NCR's capital)
    farms: () => shape(({ rect, solid }) => {
        rect(15.2, 1, 1.6, 4);
        solid.moveTo(8, 12);
        solid.arc(16, 12, 8, Math.PI, 0);
        solid.closePath();
        rect(5, 13, 22, 2.5);
        for (const x of [6.5, 11.5, 17.5, 22.5]) rect(x, 16.5, 3, 8);
        rect(4, 25, 24, 2.5);
        rect(2, 28, 28, 2.5);
    }),
    // A ruined city (Necropolis)
    ruins: () => shape(({ poly, hole }) => {
        poly([2, 31], [2, 16], [4, 14], [5, 17], [7, 13], [9, 15], [9, 31]);
        poly([11, 31], [11, 6], [14, 4], [15, 8], [17, 5], [18, 9], [18, 31]);
        poly([20, 31], [20, 14], [23, 11], [24, 15], [27, 12], [29, 16], [29, 31]);
        for (const [x, y] of [[13, 11], [13, 16], [13, 21], [22, 19], [22, 24], [4, 20], [25, 19]]) hole(x, y, 2.2, 2.2);
    }),
    // A walled town with a gate (the Hub)
    walls: () => shape(({ poly, holePoly }) => {
        poly([2, 30], [2, 11], [6, 11], [6, 14], [9, 14], [9, 11], [13, 11], [13, 14], [19, 14], [19, 11],
            [23, 11], [23, 14], [26, 14], [26, 11], [30, 11], [30, 30]);
        holePoly([13, 30], [13, 23], [14, 21], [16, 20], [18, 21], [19, 23], [19, 30]);
    }),
    // A monument (Baker's giant thermometer)
    thermometer: () => shape(({ poly, rect }) => {
        poly([16, 1], [19, 5], [19, 24], [13, 24], [13, 5]);
        rect(10, 24, 12, 3);
        rect(7, 27.5, 18, 3.5);
    }),
    // The military star (the Mojave Outpost)
    statues: () => shape(({ solid, poly }) => {
        // A ring (its inside wound the other way, so it stays open), and the star in it
        solid.moveTo(30, 16);
        solid.arc(16, 16, 14, 0, Math.PI * 2);
        solid.moveTo(27, 16);
        solid.arc(16, 16, 11, Math.PI * 2, 0, true);
        poly(...star(16, 16.8, 9.5, 3.9));
    }),
    // Dinky the Dinosaur (Novac)
    dinosaur: () => shape(({ poly, holeDisc }) => {
        poly([1, 28], [8, 22], [13, 17], [17, 14], [19, 9], [20, 4], [23, 2], [28, 3], [30, 6], [25, 7.5], [23, 9],
            [22, 13], [24, 17], [27, 21], [25, 22], [22, 20], [21, 24], [22, 31], [18.5, 31], [17, 26], [12, 26],
            [12, 31], [8.5, 31], [8.5, 25]);
        holeDisc(25.5, 4.5, 1);
    }),
    // A roller coaster (Primm)
    coaster: () => shape(({ solid, poly, rect }) => {
        solid.moveTo(20, 13);
        solid.arc(12, 13, 8, 0, Math.PI * 2);
        solid.moveTo(17.2, 13);
        solid.arc(12, 13, 5.2, Math.PI * 2, 0, true);
        poly([17, 19], [29, 5], [31, 7], [20, 21]);
        rect(1, 27.5, 30, 3);
        for (const [x, top] of [[5, 20], [11, 21], [18, 19], [26, 10]]) rect(x, top, 2, 27.5 - top);
    }),
    // A settlement house (Goodsprings)
    village: () => shape(({ poly, rect, hole }) => {
        poly([1, 16], [16, 3], [31, 16]);
        rect(22, 5, 3.5, 7);
        rect(5, 16, 22, 14);
        hole(14, 21, 4.5, 9);
        hole(8, 19, 4, 4);
        hole(20.5, 19, 4, 4);
    }),
    // Pick and shovel (Sloan's quarry)
    quarry: () => shape(({ poly, rect }) => {
        poly([4, 27.5], [6.5, 30], [26.5, 9], [24, 6.5]);
        poly([15, 4], [22, 4], [28, 8], [31, 14], [26, 11], [21, 8], [15, 7]);
        poly([25.5, 30], [28, 27.5], [9.5, 8.5], [7, 11]);
        poly([2, 2], [9, 3], [11.5, 7], [7, 11.5], [3, 9]);
        rect(24.5, 28, 6, 2.5);
    }),
    // The Strip's skyline, the Lucky 38 over it all (New Vegas)
    strip: () => shape(({ rect, solid, hole }) => {
        rect(15.5, 0, 1, 5);
        rect(14.5, 9, 3, 22);
        solid.moveTo(22, 8);
        solid.ellipse(16, 8, 6, 3, 0, 0, Math.PI * 2);
        rect(2, 18, 5, 13);
        rect(8, 13, 5, 18);
        rect(19, 15, 5, 16);
        rect(25, 20, 5, 11);
        for (const [x, y] of [[3.5, 21], [3.5, 25], [9.5, 16], [9.5, 20], [9.5, 24], [20.5, 18], [20.5, 22], [26.5, 23]]) hole(x, y, 2, 2);
    }),
};

const iconCache = {};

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

// A location icon: filled once visited, outlined until then
function icon(context, kind, x, y, filled, color) {
    const { solid, holes } = iconCache[kind] ||= (ICONS[kind] || ICONS.village)();
    const size = ICON_SIZE * ICON_SCALE;
    const left = Math.round(x - size / 2);
    const top = Math.round(y - size - 10);

    // A dark tile behind it, like the boxed icons on the Pip-Boy's key
    const pad = 7;
    context.save();
    context.fillStyle = 'rgba(12, 7, 2, 0.82)';
    context.strokeStyle = filled ? 'rgba(255, 182, 66, 0.85)' : 'rgba(255, 182, 66, 0.5)';
    context.lineWidth = 3;
    context.beginPath();
    context.roundRect(left - pad, top - pad, size + pad * 2, size + pad * 2, 6);
    context.fill();
    context.stroke();
    context.restore();

    context.save();
    context.translate(left, top);
    context.scale(ICON_SCALE, ICON_SCALE);
    context.lineJoin = 'round';

    // A dark edge, so it reads over the relief
    context.strokeStyle = DARK;
    context.lineWidth = 5;
    context.stroke(solid);
    context.fillStyle = DARK;
    context.fill(solid);

    context.shadowColor = 'rgba(255, 170, 60, 0.8)';
    context.shadowBlur = 8;
    if (filled) {
        context.fillStyle = color;
        context.fill(solid);
        context.shadowBlur = 0;
        context.fillStyle = DARK;
        context.fill(holes);
    } else {
        context.strokeStyle = color;
        context.lineWidth = 2.4;
        context.stroke(solid);
        context.shadowBlur = 0;
        context.lineWidth = 1.6;
        context.stroke(holes);
    }
    context.restore();
    return { left: left - pad, top: top - pad, width: size + pad * 2, height: size + pad * 2 };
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
    context.font = `${highlight ? 34 : 30}px ${FONT}`;
    context.textBaseline = 'middle';
    const width = context.measureText(words).width;
    const gap = 16;
    const spots = {
        above: [x - width / 2, y - 96],
        below: [x - width / 2, y + gap + 8],
        left: [x - 42 - width, y - 40],
        right: [x + 42, y - 40],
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
    context.beginPath();                    // Fallout 4's arrow: a plain, sharp triangle
    context.moveTo(18, 0);
    context.lineTo(-10, -11);
    context.lineTo(-10, 11);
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
