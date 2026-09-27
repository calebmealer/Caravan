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
// The classic Fallout map's colors: amber ink on dark brown
const AMBER = 'rgb(242, 176, 84)';
const AMBER_BRIGHT = 'rgb(255, 222, 150)';
const DARK = 'rgba(24, 17, 11, 0.95)';
const TRAIL = 'rgb(255, 128, 48)';
const LEGION = 'rgb(214, 84, 64)';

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
    context.font = `${highlight ? 28 : 24}px VT323, ui-monospace, monospace`;
    const width = context.measureText(words).width;
    const height = highlight ? 22 : 19;
    const gap = 14;
    const spots = {
        above: [x - width / 2, y - gap - height],
        below: [x - width / 2, y + gap],
        left: [x - gap - width, y - height / 2],
        right: [x + gap, y - height / 2],
    };
    let [left, top] = spots[side] || spots.above;
    left = Math.min(Math.max(left, 44), map.width * ZOOM - width - 44);
    top = Math.min(Math.max(top, 40), map.height * ZOOM - height - 40);

    // Amber lettering with a dark edge, so it reads over the relief
    context.textBaseline = 'middle';
    context.lineJoin = 'round';
    context.lineWidth = 5;
    context.strokeStyle = DARK;
    context.strokeText(words, left, top + height / 2 + 1);
    context.fillStyle = highlight ? AMBER_BRIGHT : AMBER;
    context.fillText(words, left, top + height / 2 + 1);
    if (highlight) context.fillRect(left, top + height + 1, width, 2);
}

// The key, in the corner
function legend(context) {
    const x = 44;
    const y = map.height * ZOOM - 132;
    context.font = '22px VT323, ui-monospace, monospace';
    const width = 58 + Math.max(...[text.mapKeyTrail, text.mapKeyAhead, text.mapKeyNext].map((words) => context.measureText(words).width));
    context.fillStyle = DARK;
    context.strokeStyle = AMBER;
    context.lineWidth = 2;
    context.beginPath();
    context.rect(x, y, width, 92);
    context.fill();
    context.stroke();
    context.textBaseline = 'middle';
    context.fillStyle = AMBER;
    const rows = [
        [text.mapKeyTrail, (cx, cy) => { context.fillStyle = TRAIL; context.fillRect(cx - 10, cy - 2, 20, 4); }],
        [text.mapKeyAhead, (cx, cy) => { context.fillStyle = AMBER; for (let i = -10; i < 10; i += 8) context.fillRect(cx + i, cy - 1, 4, 3); }],
        [text.mapKeyNext, (cx, cy) => { context.strokeStyle = AMBER_BRIGHT; context.beginPath(); context.arc(cx, cy, 7, 0, Math.PI * 2); context.stroke(); }],
    ];
    rows.forEach(([words, mark], i) => {
        const cy = y + 20 + i * 26;
        mark(x + 24, cy);
        context.fillStyle = AMBER;
        context.fillText(words, x + 44, cy + 1);
    });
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

    // The regions and factions, spaced out in capitals; the NCR's in a box round its bear
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    for (const region of map.regions) {
        const words = region.name.split('').join(' ');
        context.font = `${region.box ? 22 : 26}px VT323, ui-monospace, monospace`;
        const x = region.x * ZOOM;
        const y = region.y * ZOOM;
        context.fillStyle = region.color === 'legion' ? LEGION : 'rgba(242, 176, 84, 0.72)';
        context.fillText(words, x, y);
        if (region.box) {
            const width = context.measureText(words).width + 24;
            context.strokeStyle = 'rgba(242, 176, 84, 0.6)';
            context.lineWidth = 2;
            context.strokeRect(x - width / 2, y - 64, width, 82);
        }
    }
    context.textAlign = 'left';

    // The road ahead, dashed in pale ink
    context.lineCap = 'round';
    context.setLineDash([8, 8]);
    context.strokeStyle = 'rgba(255, 222, 150, 0.85)';
    context.lineWidth = 3;
    context.beginPath();
    road.slice(here.passed).forEach(([x, y], i) => (i ? context.lineTo(x, y) : context.moveTo(x, y)));
    context.stroke();
    context.setLineDash([]);

    // The trail behind, a bright line with a glow
    const trail = [...road.slice(0, here.passed + 1), [here.x * ZOOM, here.y * ZOOM]];
    context.save();
    context.strokeStyle = TRAIL;
    context.lineWidth = 5;
    context.shadowColor = 'rgba(255, 140, 60, 0.8)';
    context.shadowBlur = 8;
    context.beginPath();
    trail.forEach(([x, y], i) => (i ? context.lineTo(x, y) : context.moveTo(x, y)));
    context.stroke();
    context.restore();

    // The stops: filled in red once reached, the next one ringed
    const next = landmarks[state.nextLandmark]?.name;
    stops.forEach((stop) => {
        const x = stop.x * ZOOM;
        const y = stop.y * ZOOM;
        const reached = state.miles >= stop.mile;
        context.beginPath();
        context.arc(x, y, stop.town ? 6 : 5, 0, Math.PI * 2);
        context.fillStyle = reached ? TRAIL : DARK;
        context.fill();
        context.lineWidth = 2.5;
        context.strokeStyle = reached ? AMBER_BRIGHT : AMBER;
        context.stroke();

        if (stop.name === next) {
            context.beginPath();
            context.arc(x, y, 13, 0, Math.PI * 2);
            context.lineWidth = 2.5;
            context.strokeStyle = AMBER_BRIGHT;
            context.stroke();
        }
    });
    stops.forEach((stop) => label(context, stop.name, stop.x * ZOOM, stop.y * ZOOM, stop.label, stop.name === next));

    // The caravan: a little amber wagon on the road, with a pointer over it
    const x = here.x * ZOOM;
    const y = here.y * ZOOM;
    if (images.wagon_hd?.complete) {
        // The wagon's silhouette in a color: dark for its outline, amber on top
        const silhouette = (color) => {
            const icon = document.createElement('canvas');
            icon.width = 72;
            icon.height = 40;
            const iconContext = icon.getContext('2d');
            iconContext.drawImage(images.wagon_hd, 0, 0, 144, 80, 0, 0, 72, 40);
            iconContext.globalCompositeOperation = 'source-atop';
            iconContext.fillStyle = color;
            iconContext.fillRect(0, 0, 72, 40);
            return icon;
        };
        const edge = silhouette(DARK);
        for (const [dx, dy] of [[-3, 0], [3, 0], [0, -3], [0, 3]]) context.drawImage(edge, x - 36 + dx, y - 32 + dy);
        context.drawImage(silhouette(AMBER_BRIGHT), x - 36, y - 32);
    }
    context.fillStyle = TRAIL;
    context.strokeStyle = DARK;
    context.lineWidth = 3;
    context.beginPath();
    context.moveTo(x, y - 36);
    context.lineTo(x - 9, y - 52);
    context.lineTo(x + 9, y - 52);
    context.closePath();
    context.stroke();
    context.fill();

    legend(context);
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
