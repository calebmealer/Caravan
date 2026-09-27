// The map of the route: an old road map with the stops marked, the trail the caravan
// has come by, the road ahead, and the wagon where it is now. The picture is painted
// by tools/make_map_art.py, which also works out where the stops and the road are.

import { map } from '../data/map_route.js';
import { landmarks } from '../data/trail.js';
import * as text from '../data/text.js';
import { images } from './assets.js';
import { milesToNextLandmark, trailLength } from './caravan.js';
import * as ui from './ui.js';
import { escapeHtml, fill } from './util.js';

const ZOOM = 4;                         // the map is drawn this many times its painted size
const INK = 'rgba(58, 38, 28, 0.9)';
const TRAIL = 'rgb(176, 44, 34)';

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

// Where the caravan is on the road: the point, and how many road points it has passed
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
    return { x: x0 + (x1 - x0) * t, y: y0 + (y1 - y0) * t, passed: before.road + i - 1 };
}

function label(context, words, x, y, side, highlight) {
    context.font = `${highlight ? 26 : 22}px VT323, ui-monospace, monospace`;
    const width = context.measureText(words).width + 10;
    const height = highlight ? 24 : 21;
    const gap = 12;
    const spots = {
        above: [x - width / 2, y - gap - height],
        below: [x - width / 2, y + gap],
        left: [x - gap - width, y - height / 2],
        right: [x + gap, y - height / 2],
    };
    let [left, top] = spots[side] || spots.above;
    left = Math.min(Math.max(left, 20), map.width * ZOOM - width - 20);
    top = Math.min(Math.max(top, 16), map.height * ZOOM - height - 16);

    context.fillStyle = highlight ? 'rgba(120, 30, 24, 0.9)' : 'rgba(58, 40, 30, 0.78)';
    context.beginPath();
    context.roundRect(left, top, width, height, 4);
    context.fill();
    context.fillStyle = highlight ? '#fff1d0' : '#f1e3c2';
    context.textBaseline = 'middle';
    context.fillText(words, left + 5, top + height / 2 + 1);
}

// Draws the map onto a canvas (map.width x map.height, times ZOOM)
export function drawMap(canvas, state) {
    const context = canvas.getContext('2d');
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.imageSmoothingEnabled = false;

    if (images.map?.complete) context.drawImage(images.map, 0, 0, map.width * ZOOM, map.height * ZOOM);

    const stops = stopsOnMap();
    const here = caravanAt(state.miles, stops);
    const road = map.road.map(([x, y]) => [x * ZOOM, y * ZOOM]);

    // Region names in faded ink
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.font = '30px VT323, ui-monospace, monospace';
    context.fillStyle = 'rgba(70, 44, 30, 0.35)';
    for (const region of map.regions) {
        context.fillText(region.name.split('').join(' '), region.x * ZOOM, region.y * ZOOM);
    }
    context.textAlign = 'left';

    // The road ahead, dashed in pale ink
    context.lineCap = 'round';
    context.setLineDash([6, 8]);
    context.strokeStyle = 'rgba(250, 238, 206, 0.8)';
    context.lineWidth = 3;
    context.beginPath();
    road.slice(here.passed).forEach(([x, y], i) => (i ? context.lineTo(x, y) : context.moveTo(x, y)));
    context.stroke();
    context.setLineDash([]);

    // The trail behind, in red dots
    context.fillStyle = TRAIL;
    let carried = 0;
    const trail = [...road.slice(0, here.passed + 1), [here.x * ZOOM, here.y * ZOOM]];
    for (let i = 1; i < trail.length; ++i) {
        const [x0, y0] = trail[i - 1];
        const [x1, y1] = trail[i];
        const length = Math.hypot(x1 - x0, y1 - y0);
        for (let d = carried; d < length; d += 10) {
            const t = d / length;
            context.beginPath();
            context.arc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 2.6, 0, Math.PI * 2);
            context.fill();
        }
        carried = (carried - length) % 10;
        if (carried < 0) carried += 10;
    }

    // The stops: filled in red once reached, the next one ringed
    const next = landmarks[state.nextLandmark]?.name;
    stops.forEach((stop) => {
        const x = stop.x * ZOOM;
        const y = stop.y * ZOOM;
        const reached = state.miles >= stop.mile;
        context.beginPath();
        context.arc(x, y, stop.town ? 7 : 5.5, 0, Math.PI * 2);
        context.fillStyle = reached ? TRAIL : '#f4e8cc';
        context.fill();
        context.lineWidth = 2.5;
        context.strokeStyle = INK;
        context.stroke();

        if (stop.name === next) {
            context.beginPath();
            context.arc(x, y, 12, 0, Math.PI * 2);
            context.lineWidth = 2.5;
            context.strokeStyle = 'rgba(176, 44, 34, 0.9)';
            context.stroke();
        }
    });
    stops.forEach((stop) => label(context, stop.name, stop.x * ZOOM, stop.y * ZOOM, stop.label, stop.name === next));

    // The caravan: a little wagon on the road, with a flag over it
    const x = here.x * ZOOM;
    const y = here.y * ZOOM;
    if (images.wagon_hd?.complete) {
        context.save();
        context.imageSmoothingEnabled = true;
        context.shadowColor = 'rgba(40, 24, 16, 0.8)';
        context.shadowBlur = 4;
        context.drawImage(images.wagon_hd, 0, 0, 144, 80, x - 36, y - 32, 72, 40);
        context.restore();
    }
    context.fillStyle = INK;
    context.fillRect(x - 1, y - 58, 3, 28);
    context.fillStyle = TRAIL;
    context.beginPath();
    context.moveTo(x + 2, y - 58);
    context.lineTo(x + 22, y - 51);
    context.lineTo(x + 2, y - 44);
    context.fill();
}

// Where the caravan is, in words
function whereText(state) {
    const next = landmarks[state.nextLandmark];
    const miles = milesToNextLandmark(state);
    return fill(miles > 0 ? text.mapWhere : text.mapWhereAt, { miles: state.miles, total: trailLength, name: next.name, n: miles });
}

// The map screen, from the trail menu or a town
export async function showMap(state) {
    const html = `<header class="panel-head"><h1>${escapeHtml(text.mapHeading)}</h1>` +
        '<button class="back" data-back type="button">Back</button></header>' +
        `<div class="panel-body map-body"><canvas class="route-map" width="${map.width * ZOOM}" height="${map.height * ZOOM}"></canvas>` +
        `<p class="map-caption">${escapeHtml(whereText(state))}</p></div>`;

    await ui.screen(html, (element) => {
        const canvas = element.querySelector('.route-map');
        drawMap(canvas, state);
        // Draw again once the lettering's font has loaded, if it wasn't already
        document.fonts?.ready.then(() => drawMap(canvas, state));
    }, { back: () => null });
}
