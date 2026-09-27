// The weather on the trail: dust storms, rain, and radstorms. Weather is only for
// looks. The scene picks one each travel day and asks it to draw its layers at
// the right depths: things far off (a dust wall, lightning on the horizon), on
// the ground (puddles), and in the air in front of everything (rain, grit).

import * as audio from './audio.js';
import { rgba } from './lighting.js';
import { rand, randRange } from './util.js';

const WIDTH = 432;
const HEIGHT = 200;
const SCALE = 2;
const BG_WIDTH = 512;

const ROAD_TOP = 146;           // the asphalt, in the near layer
const ROAD_BOTTOM = 158;
const GROUND_BOTTOM = 178;

// A strip of billowing dust, made once and scrolled: overlapping puffs in three
// tones, lit from above
let billows = null;

function billowStrip() {
    if (billows) return billows;

    billows = document.createElement('canvas');
    billows.width = BG_WIDTH * SCALE;
    billows.height = 64 * SCALE;
    const context = billows.getContext('2d');
    context.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    const tones = [[150, 116, 80], [184, 148, 104], [214, 184, 138]];

    for (const [tone, lift] of [[0, 0], [1, -4], [2, -9]]) {
        context.fillStyle = rgba(tones[tone], 1);

        for (let x = -20; x < BG_WIDTH + 20; x += 9) {
            const r = 10 + ((x * 7919 + tone * 31) % 11);
            const y = 40 + lift + ((x * 104729) % 9) - tone * 3;
            // Wrap the puffs so the strip tiles
            for (const wrap of [0, BG_WIDTH, -BG_WIDTH]) {
                context.beginPath();
                context.arc(x + wrap, y, r - tone * 2, 0, Math.PI * 2);
                context.fill();
            }
        }
    }

    context.fillStyle = rgba(tones[0], 1);
    context.fillRect(0, 48, BG_WIDTH, 16);
    return billows;
}

// A jagged bolt from the clouds down to the horizon, with a branch
function makeBolt(x) {
    const points = [[x, 18]];
    let y = 18;

    while (y < 112) {
        y += randRange(6, 12);
        x += randRange(-7, 7);
        points.push([x, Math.min(y, 112)]);
    }

    const from = points[randRange(1, 3)];
    const branch = [from];
    let [bx, by] = from;

    for (let i = 0; i < 3; ++i) {
        bx += randRange(3, 9) * (rand(2) ? 1 : -1);
        by += randRange(5, 10);
        branch.push([bx, by]);
    }

    return { points, branch };
}

export class Weather {
    // kind: 'dust', 'rain', 'radstorm', 'heat', or null. wet: the road is still wet
    // from yesterday's rain, so there are puddles (drying, and fewer) but no rain.
    // camp: the crew is camped for the night, off the road (no puddles).
    constructor(kind, { wet = false, camp = false } = {}) {
        this.kind = kind;
        this.wet = wet && !camp && kind !== 'rain';
        this.time = 0;
        this.motes = [];
        this.drops = [];
        this.splashes = [];
        this.puddles = [];
        this.bolt = null;
        this.boltTime = 0;
        this.flashTime = 0;
        this.boltWait = randRange(20, 60) / 10;
        this.thunderWait = 0;

        if (kind === 'dust') {
            // Wind-blown streaks and grit: long thin ones fast, short ones slower
            this.motes = Array.from({ length: 70 }, () => ({
                x: rand(WIDTH), y: randRange(10, 175), speed: randRange(120, 260), length: randRange(3, 12), grit: rand(4) === 0,
            }));
        }

        if (kind === 'rain' || kind === 'radstorm') {
            const count = kind === 'rain' ? 170 : 60;
            this.drops = Array.from({ length: count }, () => ({
                x: rand(WIDTH + 60), y: rand(HEIGHT), speed: randRange(230, 330), length: randRange(4, 8), near: randRange(40, 100) / 100,
            }));
        }

        if ((kind === 'rain' || wet) && !camp) {
            // Puddles along the road, fixed to it as it scrolls past
            const count = kind === 'rain' ? 6 : 4;
            this.puddles = Array.from({ length: count }, (_, index) => ({
                x: index * (BG_WIDTH / count) + randRange(0, 50), y: randRange(ROAD_TOP + 2, ROAD_BOTTOM + 8),
                width: kind === 'rain' ? randRange(10, 26) : randRange(7, 16),
            }));
        }

        if (kind === 'radstorm') {
            // Motes of glowing grit drifting on the wind
            this.motes = Array.from({ length: 30 }, () => ({
                x: rand(WIDTH), y: randRange(20, 175), speed: randRange(18, 50), length: 1, glow: rand(3) === 0,
            }));
        }
    }

    // Starts (or stops) the sound of rain for this weather
    listen() {
        audio.ambience(this.stormy ? 'rain' : null);
    }

    get stormy() {
        return this.kind === 'rain' || this.kind === 'radstorm';
    }

    // How thick the dust is right now: it comes and goes in gusts
    gust() {
        return 0.72 + 0.28 * Math.sin(this.time * 0.9) * Math.sin(this.time * 0.37 + 1);
    }

    update(seconds, moving) {
        this.time += seconds;

        for (const mote of this.motes) {
            mote.x -= mote.speed * seconds;
            mote.y += mote.speed * seconds * (this.kind === 'radstorm' ? Math.sin(this.time + mote.x * 0.05) * 0.3 : 0.04);
            if (mote.y > 178) mote.y = randRange(10, 60);
            if (mote.x < -8) mote.x = WIDTH + 4;
        }

        for (const drop of this.drops) {
            drop.y += drop.speed * seconds * drop.near;
            drop.x -= drop.speed * seconds * drop.near * 0.28;

            if (drop.y > GROUND_BOTTOM - (1 - drop.near) * 40) {
                // Near drops splash on the ground
                if (drop.near > 0.7 && this.splashes.length < 40) {
                    this.splashes.push({ x: drop.x, y: randRange(ROAD_TOP - 2, GROUND_BOTTOM), time: 0.18 });
                }
                drop.y = randRange(-20, 0);
                drop.x = rand(WIDTH + 60);
            }
        }

        for (const splash of this.splashes) {
            splash.time -= seconds;
            if (moving) splash.x -= 66 * seconds;
        }
        this.splashes = this.splashes.filter((splash) => splash.time > 0);

        // Lightning now and then
        if (this.stormy) {
            this.boltTime = Math.max(this.boltTime - seconds, 0);
            this.flashTime = Math.max(this.flashTime - seconds, 0);
            this.boltWait -= seconds;

            if (this.boltWait <= 0) {
                this.bolt = makeBolt(randRange(40, WIDTH - 40));
                this.boltTime = 0.32;
                this.flashTime = 0.22;
                this.boltWait = this.kind === 'radstorm' ? randRange(25, 70) / 10 : randRange(60, 160) / 10;

                if (this.kind === 'radstorm') audio.play('geiger');
                // Thunder follows the flash, later the farther off it struck
                this.thunderWait = randRange(5, 22) / 10;
            }

            if (this.thunderWait > 0) {
                this.thunderWait -= seconds;
                if (this.thunderWait <= 0) audio.play('thunder');
            }
        }
    }

    // The morning after rain, a rainbow stands opposite the sun, fading by midday
    drawRainbow(context, sun, dayProgress) {
        if (!this.wet || !sun.day) return;

        const strength = Math.max(0, 1 - Math.max(dayProgress - 0.12, 0) / 0.35) * 0.32;

        if (strength < 0.02) return;

        const colors = [[236, 80, 70], [246, 160, 70], [244, 226, 110], [120, 200, 110], [90, 150, 220], [140, 110, 200]];
        const cx = WIDTH - sun.x;
        context.lineWidth = 1.5;
        colors.forEach((color, band) => {
            context.strokeStyle = rgba(color, strength);
            context.beginPath();
            context.arc(cx, 132, 86 - band * 1.5, Math.PI, Math.PI * 2);
            context.stroke();
        });
    }

    // A darker, heavier sky for rain and radstorms, over the sky and clouds
    drawOvercast(context) {
        if (!this.stormy) return;

        const color = this.kind === 'rain' ? [70, 78, 92] : [70, 96, 50];
        const sky = context.createLinearGradient(0, 0, 0, 110);
        sky.addColorStop(0, rgba(color, 0.55));
        sky.addColorStop(1, rgba(color, 0.12));
        context.fillStyle = sky;
        context.fillRect(0, 0, WIDTH, 110);
    }

    // Things far off: the dust wall rolling in, lightning on the horizon
    drawFar(context, light, scrollFar) {
        if (this.kind === 'dust') {
            const strip = billowStrip();
            const offset = (scrollFar * 2 + this.time * 14) % BG_WIDTH;
            context.globalAlpha = 0.7 * this.gust();
            for (const x of [-offset, BG_WIDTH - offset]) context.drawImage(strip, x, 58, BG_WIDTH, 64);
            context.globalAlpha = 1;
        }

        if (this.bolt && this.boltTime > 0) {
            // Flickering: on, off, on again
            const on = this.boltTime > 0.24 || (this.boltTime < 0.16 && this.boltTime > 0.04);

            if (on) {
                const glow = this.kind === 'radstorm' ? [180, 255, 120] : [226, 236, 255];
                context.strokeStyle = rgba(glow, 0.95);
                context.lineWidth = 1;
                context.beginPath();
                for (const line of [this.bolt.points, this.bolt.branch]) {
                    context.moveTo(...line[0]);
                    for (const point of line.slice(1)) context.lineTo(...point);
                }
                context.stroke();
                context.strokeStyle = rgba(glow, 0.25);
                context.lineWidth = 3;
                context.stroke();
            }
        }
    }

    // On the ground, under the caravan: the wet road's sheen, and puddles mirroring
    // the sky, rippling in the rain
    drawGround(context, light, scrollNear) {
        if (!this.puddles.length) return;

        if (this.kind === 'rain') {
            // Wet asphalt: darker, with long glints of sky that slide along with the road
            context.fillStyle = 'rgba(20, 24, 36, 0.2)';
            context.fillRect(0, ROAD_TOP - 2, WIDTH, ROAD_BOTTOM - ROAD_TOP + 2);
            context.fillStyle = rgba(light.skyBottom, 0.22);
            for (let i = 0; i < 9; ++i) {
                const x = ((i * 61 - scrollNear) % BG_WIDTH + BG_WIDTH) % BG_WIDTH - 30;
                context.fillRect(x, ROAD_TOP + (i * 5) % 12, 18 + (i * 7) % 16, 0.5);
            }
        }

        for (const puddle of this.puddles) {
            const x = ((puddle.x - scrollNear) % BG_WIDTH + BG_WIDTH) % BG_WIDTH - 20;

            if (x > WIDTH + 20) continue;

            const w = puddle.width;
            const h = Math.max(2, w / 7);
            const cx = x + w / 2;
            const sky = context.createLinearGradient(0, puddle.y - h, 0, puddle.y + h);
            sky.addColorStop(0, rgba(light.skyBottom, 0.95));
            sky.addColorStop(1, rgba(light.skyTop, 0.95));
            context.fillStyle = rgba([40, 36, 36], 0.6);                     // wet edge
            context.beginPath();
            context.ellipse(cx, puddle.y + 0.5, w / 2 + 1.5, h + 1, 0, 0, Math.PI * 2);
            context.fill();
            context.fillStyle = sky;
            context.beginPath();
            context.ellipse(cx, puddle.y, w / 2, h, 0, 0, Math.PI * 2);
            context.fill();
            context.fillStyle = rgba([255, 255, 255], 0.35);                // a glint on the far edge
            context.fillRect(cx - w / 4, puddle.y - h + 0.5, w / 3, 0.5);

            // Rings where drops land
            for (let i = 0; i < (this.kind === 'rain' ? 2 : 0); ++i) {
                const t = (this.time * 1.7 + i * 0.5 + puddle.x * 0.13) % 1;
                const rx = cx + Math.sin(puddle.x + Math.floor(this.time * 1.7 + i * 0.5)) * w * 0.3;
                context.strokeStyle = rgba([230, 240, 250], 0.5 * (1 - t));
                context.lineWidth = 0.5;
                context.beginPath();
                context.ellipse(rx, puddle.y, 0.5 + t * 3, 0.3 + t * 1, 0, 0, Math.PI * 2);
                context.stroke();
            }
        }
    }

    // In the air in front of everything: grit, rain, splashes, and lightning's flash
    drawAir(context, light) {
        if (this.kind === 'dust') {
            const gust = this.gust();
            const bank = context.createLinearGradient(0, 70, 0, 200);
            bank.addColorStop(0, 'rgba(196, 160, 110, 0)');
            bank.addColorStop(0.5, `rgba(196, 160, 110, ${0.28 * gust})`);
            bank.addColorStop(1, `rgba(176, 140, 96, ${0.42 * gust})`);
            context.fillStyle = bank;
            context.fillRect(0, 70, WIDTH, 130);

            // Low billows racing along the ground
            const strip = billowStrip();
            const offset = (this.time * 150) % BG_WIDTH;
            context.globalAlpha = 0.24 * gust;
            for (const x of [-offset, BG_WIDTH - offset]) context.drawImage(strip, x, 112, BG_WIDTH, 64);
            context.globalAlpha = 1;

            for (const mote of this.motes) {
                if (mote.grit) {
                    context.fillStyle = 'rgba(120, 96, 70, 0.8)';
                    context.fillRect(mote.x, mote.y, 1, 0.5);
                } else {
                    context.fillStyle = `rgba(226, 200, 156, ${0.45 * gust})`;
                    context.fillRect(mote.x, mote.y + Math.sin(this.time * 3 + mote.y) * 0.5, mote.length, 0.5);
                }
            }
        }

        if (this.kind === 'radstorm') {
            for (const mote of this.motes) {
                context.fillStyle = mote.glow ? 'rgba(190, 255, 120, 0.8)' : 'rgba(150, 190, 90, 0.5)';
                context.fillRect(mote.x, mote.y, 1, 1);
            }
        }

        if (this.drops.length) {
            const tint = this.kind === 'radstorm' ? [200, 236, 170] : [206, 218, 236];
            context.lineWidth = 0.5;

            for (const drop of this.drops) {
                context.strokeStyle = rgba(tint, 0.2 + drop.near * 0.4);
                context.beginPath();
                context.moveTo(drop.x, drop.y);
                context.lineTo(drop.x + drop.length * drop.near * 0.28, drop.y - drop.length * drop.near);
                context.stroke();
            }

            for (const splash of this.splashes) {
                const t = 1 - splash.time / 0.18;
                context.fillStyle = rgba(tint, 0.6 * (1 - t));
                context.fillRect(splash.x - 1 - t, splash.y - 1 - t, 0.5, 0.5);
                context.fillRect(splash.x + 1 + t, splash.y - 1 - t, 0.5, 0.5);
                context.fillRect(splash.x - 0.5, splash.y, 1.5, 0.5);
            }
        }

        if (this.flashTime > 0) {
            const color = this.kind === 'radstorm' ? [170, 255, 110] : [236, 242, 255];
            context.fillStyle = rgba(color, this.flashTime * (this.kind === 'radstorm' ? 0.9 : 1.1));
            context.fillRect(0, 0, WIDTH, HEIGHT);
        }
    }
}
