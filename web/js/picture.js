// Event pictures: small scenes built from the game's own art. Each picture is a
// strip of the trail (sky, far hills, roadside, road) at a time of day, with
// people, creatures, and props placed in it. The pictures are described in
// data/pictures.js.

import { pictures } from '../data/pictures.js';
import { images, drawFrameHD } from './assets.js';
import { lightAt, rgba } from './lighting.js';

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
const CREW_POSES = { walk: 0, stand: 8, sit: 9 };
const CREATURE_POSES = { move: 0, walk: 0, attack: 2, dead: 3, stand: 0 };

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
    gecko: ['creatures_hd', 64, 48, 0, CREATURE_POSES],
    molerat: ['creatures_hd', 64, 48, 4, CREATURE_POSES],
    bighorner: ['creatures_hd', 64, 48, 8, CREATURE_POSES],
    radscorpion: ['creatures_hd', 64, 48, 12, CREATURE_POSES],
    cazador: ['creatures_hd', 64, 48, 16, CREATURE_POSES],
    deathclaw: ['deathclaw_hd', 96, 96, 0, { stand: 0, attack: 1, lunge: 1, roar: 2, prowl: 3, move: 3, walk: 3 }, 'deathclaw_hd_lights'],
    mrHandy: ['mrhandy_hd', 88, 88, 0, { stand: 0, hover: 0, attack: 1, broken: 2, serve: 3 }, 'mrhandy_hd_lights'],
    securitron: ['securitron_hd', 88, 96, 0, { stand: 0, attack: 1, wave: 2 }, 'securitron_hd_lights'],
    wagon: ['wagon_hd', 144, 80, 0, { stand: 0, walk: 0, worn: 16, broken: 32, parked: 48 }],
    brahmin: ['brahmin_hd', 80, 64, 0, { walk: 0, graze: 4, stand: 5, rest: 6, idle: 7 }],
    fire: ['fire_hd', 64, 64, 0, { stand: 0 }],
    rock: ['cover_hd', 64, 32, 0, { stand: 0 }],
    boulder: ['cover_hd', 64, 32, 1, { stand: 0 }],
    car: ['cover_hd', 64, 32, 2, { stand: 0 }],
};

export const castNames = Object.keys(CAST);
export const effectNames = ['dust', 'radstorm', 'heat', 'glow', 'tracks', 'tilt', 'saucer', 'pond', 'crates', 'smoke', 'stealth', 'lightning'];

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

    const [art, width, height, first, poses] = cast;
    const sheet = lights ? cast[5] : art;
    const frame = first + (poses[actor.pose] ?? 0);
    const w = width / 2;
    const h = height / 2;
    const foot = actor.y ?? GROUND;
    const x = actor.x - w / 2;
    const y = foot - h + (art === 'creatures_hd' ? 2 : art === 'cover_hd' ? 3 : 1);

    // A soft shadow on the ground, for anyone standing on it
    if (!lights && actor.who !== 'cazador' && foot >= 46) {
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
    if (actor.who === 'brahmin' && !lights) {
        // Its load: the one asked for, or one picked by where it stands
        const load = actor.load ?? Math.floor(actor.x / 7) % 5;
        drawFrameHD(context, 'brahmin_loads_hd', width, height, load * 8 + frame, x, y, Boolean(actor.flip));
    }
    context.globalAlpha = 1;

    if (actor.tilt) context.restore();
}

// Draws the picture called `name` onto a canvas (400x120). `region` is where the
// caravan is: california, mojave, or vegas.
export function drawPicture(canvas, name, region) {
    const spec = pictures[name] || pictures.road;
    const context = canvas.getContext('2d');
    context.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    context.imageSmoothingEnabled = false;

    const where = regionOf(spec, region);
    const effects = new Set(spec.effects || []);
    const light = lightAt(spec.time ?? 35, effects.has('dust') ? 'dust' : effects.has('heat') ? 'heat' : null);
    const view = spec.view ?? hash(name) % 300;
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
    const near = where === 'california' ? 'bg_near_california' : 'bg_near_mojave';
    // Farther layers sit lower in the frame, opening up a band of sky above them
    const layers = [['bg_ridge', 1, view * 0.3, 16], [far, 0.72, view * 0.6, 14], [mid, 0.38, view, 10]];

    const graded = (draw, depth) => {
        layerContext.globalCompositeOperation = 'source-over';
        layerContext.clearRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT);
        draw(layerContext);
        layerContext.globalCompositeOperation = 'source-atop';
        const dark = light.dark * (0.55 + 0.45 * (1 - depth));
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
        for (let i = 0; i < 8; ++i) {
            context.fillStyle = `rgba(120, 116, 120, ${0.35 - i * 0.035})`;
            context.beginPath();
            context.arc((spec.smokeX ?? 100) + i * 2, 40 - i * 5, 2 + i, 0, Math.PI * 2);
            context.fill();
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
