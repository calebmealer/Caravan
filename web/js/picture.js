// Event pictures: small scenes built from the game's own art. Each picture is a
// strip of the trail (sky, far hills, roadside, road) at a time of day, with
// people, creatures, and props placed in it. The pictures are described in
// data/pictures.js.

import { pictures } from '../data/pictures.js';
import { images, drawFrameHD } from './assets.js';
import { lightAt, rgba } from './lighting.js';
import * as crew from './crew.js';
import { LANDMARK_HD } from './scene.js';
import { trimmed } from './pipview.js';

// The picture is 200x60 in layout pixels (400x120 on the canvas), a crop of the
// travel scene from just above the horizon down to the road.
export const PICTURE_WIDTH = 200;
export const PICTURE_HEIGHT = 60;
const SCALE = 2;
const WORLD_TOP = 94;          // the scene's y at the top of the picture
const GROUND = 56;             // where feet stand, in picture pixels

// Who can appear in a picture, and how to draw them: the sheet, its frame size,
// the first frame for this one, frames for each pose, and a sheet of parts that
// glow in the dark (like eyes), if any
const PEOPLE_POSES = { run: 0, walk: 0, aim: 2, fire: 3, down: 4, stand: 0 };
const CREW_POSES = { walk: 0, stand: 8, sit: 9, aim: 10, fire: 10 };
const CREATURE_POSES = { move: 0, walk: 0, attack: 2, dead: 3, stand: 0 };
const EXTRA_POSES = { walk: 0, move: 0, run: 1, stand: 2, aim: 3, fire: 3, sit: 2 };

const CAST = {
    raider: ['enemies_hd', 48, 64, 0, PEOPLE_POSES],
    viper: ['enemies_hd', 48, 64, 5, PEOPLE_POSES],
    jackal: ['enemies_hd', 48, 64, 10, PEOPLE_POSES],
    fiend: ['enemies_hd', 48, 64, 15, PEOPLE_POSES],
    powderGanger: ['enemies_hd', 48, 64, 20, PEOPLE_POSES],
    superMutant: ['enemies_hd', 48, 64, 25, PEOPLE_POSES],
    ghoul: ['enemies_hd', 48, 64, 30, PEOPLE_POSES],
    marlow: ['crew_hd', 32, 64, 0, CREW_POSES],
    juno: ['crew_hd', 32, 64, 11, CREW_POSES],
    tom: ['crew_hd', 32, 64, 22, CREW_POSES],
    ines: ['crew_hd', 32, 64, 33, CREW_POSES],
    rook: ['crew_hd', 32, 64, 44, CREW_POSES],
    subject: ['crew_hd', 32, 64, 11, CREW_POSES],          // whoever the event is about
    partner: ['crew_hd', 32, 64, 22, CREW_POSES],          // and the other hand in a scene for two
    gecko: ['creatures_hd', 64, 48, 0, CREATURE_POSES],
    molerat: ['creatures_hd', 64, 48, 4, CREATURE_POSES],
    bighorner: ['creatures_hd', 64, 48, 8, CREATURE_POSES],
    radscorpion: ['creatures_hd', 64, 48, 12, CREATURE_POSES],
    cazador: ['creatures_hd', 64, 48, 16, CREATURE_POSES],
    deathclaw: ['deathclaw_hd', 96, 96, 0, { stand: 0, attack: 1, lunge: 1, roar: 2, prowl: 3, move: 3, walk: 3 }, 'deathclaw_hd_lights'],
    mrHandy: ['mrhandy_hd', 88, 88, 0, { stand: 0, hover: 0, attack: 1, broken: 2, serve: 3 }, 'mrhandy_hd_lights'],
    securitron: ['securitron_hd', 88, 96, 0, { stand: 0, attack: 1, wave: 2 }, 'securitron_hd_lights'],
    trooper: ['extras_hd', 48, 64, 0, EXTRA_POSES],
    mp: ['extras_hd', 48, 64, 4, EXTRA_POSES],
    khan: ['extras_hd', 48, 64, 8, EXTRA_POSES],
    legionary: ['extras_hd', 48, 64, 12, EXTRA_POSES],
    vulpes: ['extras_hd', 48, 64, 16, EXTRA_POSES],
    paladin: ['extras_hd', 48, 64, 20, EXTRA_POSES],
    follower: ['extras_hd', 48, 64, 24, EXTRA_POSES],
    prospector: ['extras_hd', 48, 64, 28, EXTRA_POSES],
    caravaneer: ['extras_hd', 48, 64, 32, EXTRA_POSES],
    wanderer: ['extras_hd', 48, 64, 36, EXTRA_POSES],
    dog: ['extras_hd', 48, 64, 40, EXTRA_POSES],
    wagon: ['wagon_hd', 144, 80, 0, { stand: 0, walk: 0, worn: 16, broken: 32, parked: 48 }],
    rivalWagon: ['wagon_rival_hd', 144, 80, 0, { stand: 0, walk: 0, parked: 4 }],   // another outfit's
    brahmin: ['brahmin_hd', 80, 64, 0, { walk: 0, graze: 4, stand: 5, rest: 6, idle: 7 }],
    fire: ['fire_hd', 64, 64, 0, { stand: 0 }],
    rock: ['cover_hd', 64, 32, 0, { stand: 0 }],
    boulder: ['cover_hd', 64, 32, 1, { stand: 0 }],
    car: ['cover_hd', 64, 32, 2, { stand: 0 }],
    // Things to stand people next to (frames of props_hd.png)
    tree: ['props_hd', 128, 128, 0, { stand: 0 }],
    table: ['props_hd', 128, 128, 1, { stand: 0 }],
    tent: ['props_hd', 128, 128, 2, { stand: 0 }],
    shack: ['props_hd', 128, 128, 3, { stand: 0 }],
    house: ['props_hd', 128, 128, 4, { stand: 0 }],
    windmill: ['props_hd', 128, 128, 5, { stand: 0 }],
    sandbags: ['props_hd', 128, 128, 6, { stand: 0 }],
    well: ['props_hd', 128, 128, 7, { stand: 0 }],
    screen: ['props_hd', 128, 128, 8, { stand: 0 }],
    barrels: ['props_hd', 128, 128, 9, { stand: 0 }],
    stall: ['props_hd', 128, 128, 10, { stand: 0 }],
    bunting: ['props_hd', 128, 128, 11, { stand: 0 }],
};

export const castNames = Object.keys(CAST);

// Pictures name the crew by the original five; each stands for the hand in that place
// in the crew (marlow is always you)
const CREW_PLACES = { marlow: 0, juno: 1, tom: 2, ines: 3, rook: 4 };

// The crew member (their place in the roster) an event is about, while its picture is drawn
let subjectArt = null;
let partnerArt = null;
export const effectNames = ['dust', 'radstorm', 'heat', 'rain', 'puddles', 'glow', 'tracks', 'tilt', 'saucer', 'pond', 'crates', 'smoke', 'stealth', 'lightning'];

// The effects each kind of trail weather adds to a picture, when the event happens that day
const WEATHER_EFFECTS = { rain: ['rain', 'puddles'], wet: ['puddles'], dust: ['dust'], radstorm: ['radstorm'], heat: ['heat'] };
const WEATHER_KINDS = ['rain', 'dust', 'radstorm', 'heat'];

// A repeatable scatter of numbers for a picture, so its rain falls the same way each time
function scatter(seed) {
    let value = seed % 2147483647 || 1;
    return () => (value = (value * 16807) % 2147483647) / 2147483647;
}

function regionOf(spec, region) {
    return spec.region && spec.region !== 'auto' ? spec.region : region || 'california';
}

// A cheap, repeatable number from a word, so each picture keeps its own view
function hash(text) {
    let value = 7;
    for (const letter of text) value = (value * 31 + letter.charCodeAt(0)) % 100000;
    return value;
}

// With `lights`, draws only the parts of the actor that glow in the dark
function drawActor(context, actor, lights = false) {
    const cast = CAST[actor.who];
    if (!cast || (lights && !cast[5])) return;

    const [art, width, height, castFirst, poses] = cast;
    // The passers-by have a sheet of their own for sitting down, one frame each
    const seated = art === 'extras_hd' && actor.pose === 'sit';
    const sheet = lights ? cast[5] : seated ? 'extras_sit_hd' : art;
    // The crew in a picture are whoever is in that place in this journey's crew
    const first = actor.who === 'subject' ? (subjectArt ?? crew.members[1].art) * 11 :
        actor.who === 'partner' ? (partnerArt ?? crew.members[2].art) * 11 :
        actor.who in CREW_PLACES ? crew.members[CREW_PLACES[actor.who]].art * 11 : castFirst;
    const frame = seated ? castFirst / 4 : first + (poses[actor.pose] ?? 0);
    const w = width / 2;
    const h = height / 2;
    const foot = actor.y ?? GROUND;
    const x = actor.x - w / 2;
    const y = foot - h + (art === 'creatures_hd' ? 2 : art === 'cover_hd' ? 3 : art === 'extras_hd' ? 0 : 1);

    // A soft shadow on the ground, for anyone standing on it
    if (!lights && !actor.reflection && actor.who !== 'cazador' && art !== 'props_hd' && foot >= 46) {
        context.fillStyle = 'rgba(28, 18, 20, 0.28)';
        context.beginPath();
        context.ellipse(actor.x, foot + 0.5, Math.max(width * 0.15, 4), 1.6, 0, 0, Math.PI * 2);
        context.fill();
    }

    if (actor.tilt) {
        context.save();
        context.translate(actor.x, foot);
        context.rotate(actor.tilt * Math.PI / 180);
        context.translate(-actor.x, -foot);
    }

    if (actor.faint) context.globalAlpha = actor.faint;
    // A brahmin's hide: the one asked for, or one picked by where it stands
    const hide = actor.who === 'brahmin' ? actor.hide ?? Math.floor(actor.x / 11) % 3 : 0;
    drawFrameHD(context, sheet, width, height, frame + (lights ? 0 : hide * 8), x, y, Boolean(actor.flip));
    if (actor.who === 'brahmin' && !lights && actor.load !== false) {
        // Its load: the one asked for, or one picked by where it stands
        const load = actor.load ?? Math.floor(actor.x / 7) % 5;
        drawFrameHD(context, 'brahmin_loads_hd', width, height, load * 8 + frame, x, y, Boolean(actor.flip));
    }
    context.globalAlpha = 1;

    if (actor.tilt) context.restore();
}

// A stop's landmark picture, small and far off, standing on the picture's horizon
function drawLandmarkIn(context, art) {
    const hd = LANDMARK_HD[art];
    const picture = hd && images[hd.name];
    if (!picture?.complete || !picture.naturalWidth) return;

    // Only the solid part of it (no smoke or glow), about as tall as the ruins around it
    const box = trimmed(picture);
    const height = Math.min(40, 40 * box.height / 130);
    const width = height * box.width / box.height;
    context.imageSmoothingEnabled = true;
    context.drawImage(picture, box.x, box.y, box.width, box.height, 104 - width / 2, 33 - height, width, height);
    context.imageSmoothingEnabled = false;
}

// Draws the picture called `name` onto a canvas (400x120). `region` is where the
// caravan is: california, mojave, or vegas. `weather` is the day's weather on the
// trail (rain, dust, radstorm, heat), which the picture shows too unless it has
// weather of its own or says "weather: false".
// `landmark` (a stop's art number in trail.js) stands on the horizon behind everyone.
// `subject` is the roster place of the crew member it's about, drawn wherever it says 'subject'.
// `partner` is the other hand in a scene for two, drawn wherever it says 'partner'.
export function drawPicture(canvas, name, region, weather = null, landmark = null, subject = null, partner = null) {
    subjectArt = subject;
    partnerArt = partner;
    const spec = pictures[name] || pictures.road;
    const context = canvas.getContext('2d');
    context.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    context.imageSmoothingEnabled = false;

    const where = regionOf(spec, region);
    const effects = new Set(spec.effects || []);
    if (weather && spec.weather !== false && !WEATHER_KINDS.some((kind) => effects.has(kind))) {
        for (const effect of WEATHER_EFFECTS[weather] || []) effects.add(effect);
    }
    const air = WEATHER_KINDS.find((kind) => effects.has(kind)) || null;
    const light = lightAt(spec.time ?? 35, air);
    const random = scatter(hash(name) + 17);
    const view = spec.view ?? hash(name) % 300;
    const puddles = [[34, 54, 22], [96 + (view % 30), 57, 16], [160, 52, 26]];      // x, y, width
    const layer = document.createElement('canvas');
    layer.width = PICTURE_WIDTH * SCALE;
    layer.height = PICTURE_HEIGHT * SCALE;
    const layerContext = layer.getContext('2d');
    layerContext.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    layerContext.imageSmoothingEnabled = false;

    // Sky
    let skyTop = light.skyTop;
    let skyBottom = light.skyBottom;
    if (effects.has('radstorm')) {
        skyTop = [40, 60, 30];
        skyBottom = [140, 170, 70];
    }
    const sky = context.createLinearGradient(0, 0, 0, 40);
    sky.addColorStop(0, rgba(skyTop, 1));
    sky.addColorStop(1, rgba(skyBottom, 1));
    context.fillStyle = sky;
    context.fillRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);

    if (light.stars > 0.3) {
        context.fillStyle = `rgba(255, 255, 255, ${light.stars * 0.8})`;
        for (let i = 0; i < 18; ++i) context.fillRect((i * 53 + view) % PICTURE_WIDTH, (i * 17) % 22, 0.5, 0.5);

        // The moon, with a soft halo, somewhere the saucer isn't
        const moonX = effects.has('saucer') ? 40 : 30 + (view * 7) % 140;
        const halo = context.createRadialGradient(moonX, 8, 0, moonX, 8, 16);
        halo.addColorStop(0, `rgba(220, 230, 255, ${0.28 * light.stars})`);
        halo.addColorStop(1, 'rgba(220, 230, 255, 0)');
        context.fillStyle = halo;
        context.fillRect(moonX - 16, 0, 32, 24);
        context.fillStyle = `rgba(240, 240, 226, ${light.stars})`;
        context.beginPath();
        context.arc(moonX, 8, 2.5, 0, Math.PI * 2);
        context.fill();
        context.fillStyle = rgba(light.skyTop, 1);
        context.beginPath();
        context.arc(moonX + 1.2, 7.4, 2.1, 0, Math.PI * 2);
        context.fill();
    }

    // Storm clouds: a heavy grey lid over the sky
    if (effects.has('rain') || effects.has('radstorm')) {
        const lid = context.createLinearGradient(0, 0, 0, 30);
        const grey = effects.has('rain') ? [66, 72, 86] : [60, 84, 44];
        lid.addColorStop(0, rgba(grey, 0.75));
        lid.addColorStop(1, rgba(grey, 0.1));
        context.fillStyle = lid;
        context.fillRect(0, 0, PICTURE_WIDTH, 30);
        for (let i = 0; i < 7; ++i) {
            context.fillStyle = rgba(grey.map((v) => v * 0.85), 0.5);
            context.beginPath();
            context.ellipse(random() * PICTURE_WIDTH, 2 + random() * 10, 16 + random() * 20, 4 + random() * 3, 0, 0, Math.PI * 2);
            context.fill();
        }
    }

    if (effects.has('saucer')) {
        context.fillStyle = 'rgba(190, 200, 210, 1)';
        context.beginPath();
        context.ellipse(150, 12, 12, 3, -0.2, 0, Math.PI * 2);
        context.fill();
        context.fillStyle = 'rgba(140, 230, 255, 0.9)';
        context.fillRect(147, 7, 6, 3);
    }

    // The land, far to near, each layer hazed and lit like the travel scene
    const far = where === 'vegas' ? 'bg_far_vegas' : `bg_far_${where}`;
    const mid = `bg_mid_${where}`;
    const near = where === 'vegas' ? 'bg_near_mojave' : `bg_near_${where}`;
    // Farther layers sit lower in the frame, opening up a band of sky above them
    const layers = [['bg_ridge', 1, view * 0.3, 16], [far, 0.72, view * 0.6, 14], [mid, 0.38, view, 10]];

    const graded = (draw, depth) => {
        layerContext.globalCompositeOperation = 'source-over';
        layerContext.clearRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
        draw(layerContext);
        layerContext.globalCompositeOperation = 'source-atop';
        // (the figures up front keep a little moonlight, so a night picture still reads)
        const dark = light.dark * (0.55 + 0.45 * (1 - depth)) * (depth === 0 ? 0.72 : 1);
        if (dark > 0.01) {
            layerContext.fillStyle = rgba([6, 8, 26], dark);
            layerContext.fillRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
        }
        if (light.lightAmount > 0.01) {
            layerContext.fillStyle = rgba(light.light, light.lightAmount);
            layerContext.fillRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
        }
        const haze = depth * light.hazeAmount + (light.extraHaze || 0) * (0.4 + depth);
        if (haze > 0.01) {
            layerContext.fillStyle = rgba(effects.has('radstorm') ? [110, 150, 60] : light.haze, haze);
            layerContext.fillRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
        }
        layerContext.globalCompositeOperation = 'source-over';
        context.drawImage(layer, 0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
    };

    const image = (ctx, name, offset, drop = 0) => {
        const picture = images[name];
        if (!picture || !picture.complete) return;
        const x = -(offset % picture.width);
        ctx.drawImage(picture, x, drop - WORLD_TOP);
        ctx.drawImage(picture, x + picture.width, drop - WORLD_TOP);
    };

    for (const [name, depth, offset, drop] of layers) graded((ctx) => image(ctx, name, offset, drop), depth);

    // The place itself, standing just behind the roadside, with less haze than the hills
    if (landmark !== null) graded((ctx) => drawLandmarkIn(ctx, landmark), 0.18);

    // The near ground and everyone in the picture, back to front
    graded((ctx) => {
        image(ctx, near, view * 2);

        if (effects.has('pond')) {
            ctx.fillStyle = 'rgba(90, 130, 110, 1)';
            ctx.beginPath();
            ctx.ellipse(100, 52, 34, 4, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = 'rgba(150, 200, 170, 1)';
            ctx.fillRect(84, 50, 12, 0.5);
        }

        if (effects.has('puddles')) {
            // Puddles on the road, holding a piece of the sky, with rings where drops land
            for (const [x, y, w] of puddles) {
                ctx.fillStyle = 'rgba(40, 34, 34, 0.55)';
                ctx.beginPath();
                ctx.ellipse(x, y + 0.5, w / 2 + 1.5, w / 8 + 1, 0, 0, Math.PI * 2);
                ctx.fill();
                const mirror = ctx.createLinearGradient(0, y - w / 8, 0, y + w / 8);
                mirror.addColorStop(0, rgba(light.skyBottom, 1));
                mirror.addColorStop(1, rgba(light.skyTop, 1));
                ctx.fillStyle = mirror;
                ctx.beginPath();
                ctx.ellipse(x, y, w / 2, w / 8, 0, 0, Math.PI * 2);
                ctx.fill();
                ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
                ctx.fillRect(x - w / 4, y - w / 8 + 0.5, w / 3, 0.5);
                if (effects.has('rain')) {
                    ctx.strokeStyle = 'rgba(230, 240, 250, 0.45)';
                    ctx.lineWidth = 0.5;
                    ctx.beginPath();
                    ctx.ellipse(x + w / 6, y, 2, 0.7, 0, 0, Math.PI * 2);
                    ctx.stroke();
                }
            }
        }

        if (effects.has('tracks')) {
            ctx.fillStyle = 'rgba(70, 50, 40, 0.8)';
            for (let i = 0; i < 6; ++i) {
                const x = 30 + i * 26;
                const y = 52 + (i % 2) * 3;
                for (const dx of [-2, 0, 2]) ctx.fillRect(x + dx, y - (dx === 0 ? 2 : 1), 1, 2);
                ctx.fillRect(x - 1, y + 1, 3, 1.5);
            }
        }

        if (effects.has('crates')) {
            for (const [x, y] of [[120, 52], [128, 55], [112, 56], [140, 54]]) {
                ctx.fillStyle = 'rgba(150, 116, 80, 1)';
                ctx.fillRect(x, y - 5, 6, 5);
                ctx.fillStyle = 'rgba(96, 70, 50, 1)';
                ctx.fillRect(x, y - 5, 6, 1);
            }
        }

        const actors = [...(spec.actors || [])].sort((a, b) => (a.y ?? GROUND) - (b.y ?? GROUND));
        for (const actor of actors) {
            const faint = effects.has('stealth') && actor.stealthy ? 0.35 : actor.faint;
            drawActor(ctx, { ...actor, faint, tilt: actor.tilt ?? (effects.has('tilt') && actor.who === 'wagon' ? -6 : 0) });
        }
    }, 0);

    // Whoever stands in or beside a puddle shows in it, upside down and a little dim
    if (effects.has('puddles')) {
        for (const [x, y, w] of puddles) {
            const standing = (spec.actors || []).filter((actor) => {
                const foot = actor.y ?? GROUND;
                return Math.abs(actor.x - x) < w / 2 + 10 && foot >= y - 4 && foot <= y + 3 && !actor.faint;
            });

            if (!standing.length) continue;

            context.save();
            context.beginPath();
            context.ellipse(x, y, w / 2, w / 8, 0, 0, Math.PI * 2);
            context.clip();
            for (const actor of standing) {
                const foot = actor.y ?? GROUND;
                context.globalAlpha = 0.55 * (1 - light.dark * 0.8);
                context.save();
                context.translate(0, 2 * foot);
                context.scale(1, -1);
                drawActor(context, { ...actor, reflection: true });
                context.restore();
            }
            context.restore();
        }
    }

    // A campfire lights up the dark around it
    if (light.dark > 0.2) {
        context.globalCompositeOperation = 'lighter';
        for (const actor of spec.actors || []) {
            if (actor.who !== 'fire') continue;
            const foot = actor.y ?? GROUND;
            const glow = context.createRadialGradient(actor.x, foot - 4, 0, actor.x, foot - 4, 38);
            glow.addColorStop(0, `rgba(255, 150, 60, ${0.42 * light.dark})`);
            glow.addColorStop(0.4, `rgba(220, 100, 40, ${0.16 * light.dark})`);
            glow.addColorStop(1, 'rgba(200, 80, 30, 0)');
            context.fillStyle = glow;
            context.fillRect(actor.x - 40, foot - 44, 80, 60);
        }
        context.globalCompositeOperation = 'source-over';
    }

    // Dark shapes in the near corners (the same ones that pass in front on the trail),
    // so the picture has a foreground to look past
    const framing = images.framing;
    if (framing?.complete && framing.naturalWidth) {
        // Only the trees (frames 1 and 2) read well cut off by the corner; one on one side,
        // picked by the picture's name, so each picture keeps its own
        const TREES = [1, 2];
        const frame = TREES[hash(name) % 2];
        const right = (hash(name) >> 2) % 2 === 1;
        const x = right ? PICTURE_WIDTH - 30 : -26;
        context.globalAlpha = 0.92;
        context.drawImage(framing, 0, frame * 128, 112, 128, x, PICTURE_HEIGHT - 58, 56, 64);
        context.globalAlpha = 1;
    }

    // Eyes that glow in the dark
    if (light.dark > 0.2) {
        context.globalCompositeOperation = 'lighter';
        context.globalAlpha = Math.min(1, light.dark * 1.6);
        for (const actor of spec.actors || []) drawActor(context, actor, true);
        context.globalAlpha = 1;
        context.globalCompositeOperation = 'source-over';
    }

    // Effects over everything
    if (effects.has('glow')) {
        const glow = context.createRadialGradient(spec.glowX ?? 100, 40, 0, spec.glowX ?? 100, 40, 30);
        glow.addColorStop(0, 'rgba(120, 255, 120, 0.45)');
        glow.addColorStop(1, 'rgba(120, 255, 120, 0)');
        context.globalCompositeOperation = 'lighter';
        context.fillStyle = glow;
        context.fillRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
        context.globalCompositeOperation = 'source-over';
    }

    if (effects.has('smoke')) {
        // A plume: dark and tight where it rises, paler and wider as it drifts off with the wind.
        // Each step is a few overlapping puffs, so it billows instead of stacking up in circles.
        const baseX = spec.smokeX ?? 100;
        const baseY = spec.smokeY ?? 42;
        for (let i = 0; i < 14; ++i) {
            const t = i / 13;
            const x = baseX + t * t * 26 + Math.sin(i * 1.3) * 1.5;
            const y = baseY - t * (baseY - 2);
            const radius = 2 + t * 7;
            const shade = Math.round(58 + t * 70);
            context.fillStyle = `rgba(${shade}, ${shade - 4}, ${shade - 2}, ${0.5 - t * 0.32})`;
            for (const [dx, dy] of [[0, 0], [radius * 0.6, radius * 0.3], [-radius * 0.5, radius * 0.4]]) {
                context.beginPath();
                context.arc(Math.round(x + dx), Math.round(y + dy), radius * (dx ? 0.7 : 1), 0, Math.PI * 2);
                context.fill();
            }
        }
    }

    if (effects.has('radstorm') || effects.has('lightning')) {
        context.strokeStyle = effects.has('radstorm') ? 'rgba(200, 255, 140, 0.9)' : 'rgba(230, 240, 255, 0.9)';
        context.lineWidth = 0.75;
        context.beginPath();
        context.moveTo(60, 0);
        context.lineTo(56, 8);
        context.lineTo(62, 11);
        context.lineTo(55, 24);
        context.stroke();
    }

    if (effects.has('rain') || effects.has('radstorm')) {
        // Slanting rain, a little of it catching the light, and splashes on the road
        const tint = effects.has('rain') ? [206, 218, 236] : [200, 236, 170];
        context.lineWidth = 0.5;
        for (let i = 0; i < (effects.has('rain') ? 90 : 35); ++i) {
            const x = random() * (PICTURE_WIDTH + 20);
            const y = random() * PICTURE_HEIGHT;
            const near = 0.4 + random() * 0.6;
            context.strokeStyle = rgba(tint, 0.2 + near * 0.4);
            context.beginPath();
            context.moveTo(x, y);
            context.lineTo(x + 1.6 * near, y - 6 * near);
            context.stroke();
        }
        context.fillStyle = rgba(tint, 0.55);
        for (let i = 0; i < 18; ++i) {
            const x = random() * PICTURE_WIDTH;
            const y = 48 + random() * 11;
            context.fillRect(x - 1, y - 0.5, 0.5, 0.5);
            context.fillRect(x + 1, y - 0.5, 0.5, 0.5);
            context.fillRect(x - 0.5, y, 1.5, 0.5);
        }
    }

    if (effects.has('dust')) {
        const bank = context.createLinearGradient(0, 10, 0, 60);
        bank.addColorStop(0, 'rgba(196, 160, 110, 0.2)');
        bank.addColorStop(1, 'rgba(176, 140, 96, 0.55)');
        context.fillStyle = bank;
        context.fillRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
        context.fillStyle = 'rgba(226, 200, 156, 0.5)';
        for (let i = 0; i < 30; ++i) context.fillRect((i * 37) % PICTURE_WIDTH, (i * 13) % 58, 4 + (i % 5), 0.5);
    }

    // Darkened edges, like a photograph
    const vignette = context.createRadialGradient(100, 30, 40, 100, 30, 120);
    vignette.addColorStop(0, 'rgba(0, 0, 0, 0)');
    vignette.addColorStop(1, 'rgba(0, 0, 0, 0.45)');
    context.fillStyle = vignette;
    context.fillRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
}

export const pictureNames = () => Object.keys(pictures);
