// The ambush minigame. Attackers pop up from behind rocks to shoot, or charge
// the caravan; tap them to shoot back. Groups and enemies are in data/fights.js.

import * as fights from '../data/fights.js';
import * as text from '../data/text.js';
import * as audio from './audio.js';
import * as ui from './ui.js';
import * as crew from './crew.js';
import { applyEffects } from './events.js';
import { pictureNames } from './picture.js';
import * as rules from '../data/rules.js';
import { drawFrame, drawFrameHD, images } from './assets.js';
import { Scene, CREW_X, CREW_Y, WIDTH, HEIGHT } from './scene.js';
import { Flash, Marks, Trigger, bonuses, buildHud, closestHit, groundShadow, lucky } from './shooting.js';
import { pick, rand, randRange } from './util.js';

// Rocks (and a wrecked car) to hide behind: top-left corner, picture, and
// whether whoever hides there faces left
const COVER = [
    { x: 10, y: 128, art: 0, flip: false },
    { x: 40, y: 148, art: 1, flip: false },
    { x: 328, y: 146, art: 1, flip: true },
    { x: 386, y: 128, art: 2, flip: true },
];

// Chargers stop when they reach the crew at either end of the caravan
const LEFT_STOP = 56;
const RIGHT_STOP = 306;

const HIDDEN_DROP = 24;     // how far below cover someone hides
const RISE_TIME = 0.25;
const FIRE_TIME = 0.22;
const ATTACK_TIME = 1.2;    // seconds between a charger's attacks
const DOWN_TIME = 1.2;
const HIT_TIME = 0.12;      // how long someone flashes white when hit
const TRACER_TIME = 0.14;

// A thin red ring around each attacker's sprite, so they stand out from the
// rocks and scenery. Made once per sheet from the sprite's own outline.
const HOSTILE = 'rgba(255, 70, 46, 0.9)';
const rings = new Map();

function ringsFor(name) {
    if (rings.has(name)) return rings.get(name);

    const image = images[name];
    if (!image || !image.complete || !image.naturalWidth) return null;

    const ring = document.createElement('canvas');
    ring.width = image.naturalWidth;
    ring.height = image.naturalHeight;
    const context = ring.getContext('2d');
    for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) context.drawImage(image, dx, dy);
    context.globalCompositeOperation = 'source-in';
    context.fillStyle = HOSTILE;
    context.fillRect(0, 0, ring.width, ring.height);
    context.globalCompositeOperation = 'destination-out';
    context.drawImage(image, 0, 0);
    rings.set(name, ring);
    return ring;
}

// The same sheet in solid white, for the flash when a shot lands
const flashes = new Map();

function whiteOf(name) {
    if (flashes.has(name)) return flashes.get(name);

    const image = images[name];
    if (!image || !image.complete || !image.naturalWidth) return null;

    const white = document.createElement('canvas');
    white.width = image.naturalWidth;
    white.height = image.naturalHeight;
    const context = white.getContext('2d');
    context.drawImage(image, 0, 0);
    context.globalCompositeOperation = 'source-in';
    context.fillStyle = '#fff6e0';
    context.fillRect(0, 0, white.width, white.height);
    flashes.set(name, white);
    return white;
}

// A crew member near where a charger attacks from, or anyone for gunfire
function victimFor(state, side) {
    const alive = state.crew.map((member, index) => (member.alive ? index : -1)).filter((index) => index >= 0);

    if (!side) return crew.pickVictim(state);

    alive.sort((a, b) => (side < 0 ? CREW_X[a] - CREW_X[b] : CREW_X[b] - CREW_X[a]));
    return alive[0] ?? 0;
}

class Enemy {
    constructor(kind, spot) {
        this.kind = kind;
        this.info = fights.enemies[kind];
        this.hits = this.info.hits;
        this.time = 0;
        this.frame = 0;
        this.dead = false;
        this.gone = false;
        this.flashTime = 0;
        this.people = this.info.sheet === 'enemies';
        this.width = this.people ? 24 : 32;
        this.height = this.people ? 32 : 24;

        if (this.info.moves === 'cover') {
            this.spot = spot;
            this.flip = spot.flip;
            this.x = spot.x + 16 - 12;
            this.drop = HIDDEN_DROP;
            this.phase = 'hidden';
            this.wait = randRange(3, 12) / 10;
        } else {
            this.side = rand(2) ? 1 : -1;       // -1 comes from the left
            this.flip = this.side > 0;
            this.x = this.side < 0 ? -this.width : WIDTH;
            this.ground = randRange(126, 142);
            this.y = this.ground;
            this.phase = 'running';
        }
    }

    // Where a shot can hit, or null if it can't be hit right now
    box() {
        if (this.dead) return null;

        if (this.spot) {
            // Mostly behind the rock (just starting to rise, or nearly ducked) can't be hit
            if (this.phase === 'hidden' || this.drop > 16) return null;

            const top = this.spot.y - 18 + this.drop;
            return [this.x + 5, top, this.x + 19, this.spot.y + 6];
        }

        return this.people ? [this.x + 4, this.y + 2, this.x + 20, this.y + 30] : [this.x + 2, this.y + 4, this.x + 30, this.y + 22];
    }

    center() {
        const box = this.box() || [this.x, this.y, this.x + this.width, this.y + this.height];
        return [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2];
    }

    hit(amount) {
        this.hits -= amount;
        this.flashTime = HIT_TIME;

        if (this.hits <= 0) {
            this.dead = true;
            this.time = 0;
        }
    }

    // Moves the enemy along; calls attack() when it hurts someone
    update(seconds, bonus, attack) {
        this.time += seconds;
        this.flashTime = Math.max(this.flashTime - seconds, 0);

        if (this.dead) {
            if (this.spot) this.drop = Math.min(this.drop + seconds * 60, HIDDEN_DROP);
            if (this.time > DOWN_TIME) this.gone = true;
            return;
        }

        if (this.spot) {
            this.updateCover(seconds, bonus, attack);
        } else {
            this.updateCharge(seconds, attack);
        }
    }

    updateCover(seconds, bonus, attack) {
        const phase = this.phase;

        if (phase === 'hidden' && this.time >= this.wait) {
            this.phase = 'rising';
            this.time = 0;
        } else if (phase === 'rising') {
            this.drop = HIDDEN_DROP * Math.max(1 - this.time / RISE_TIME, 0);

            if (this.time >= RISE_TIME) {
                this.phase = 'aiming';
                this.time = 0;
            }
        } else if (phase === 'aiming' && this.time >= this.info.aim + bonus.aim) {
            this.phase = 'firing';
            this.time = 0;
            attack(this, 0);
        } else if (phase === 'firing' && this.time >= FIRE_TIME) {
            this.phase = 'ducking';
            this.time = 0;
        } else if (phase === 'ducking') {
            this.drop = HIDDEN_DROP * Math.min(this.time / RISE_TIME, 1);

            if (this.time >= RISE_TIME) {
                this.phase = 'hidden';
                this.time = 0;
                this.wait = randRange(8, 18) / 10;
            }
        }

        this.frame = { hidden: 2, rising: 2, aiming: 2, firing: 3, ducking: 2 }[this.phase];
    }

    updateCharge(seconds, attack) {
        const info = this.info;

        if (info.moves === 'fly') this.y = this.ground - 28 + Math.sin(this.time * 5) * 10;

        if (this.phase === 'running') {
            this.x -= this.side * info.speed * seconds;
            this.frame = Math.floor(this.time * 8) % 2;

            const arrived = this.side < 0 ? this.x + this.width >= LEFT_STOP + 24 : this.x <= RIGHT_STOP;

            if (arrived) {
                this.phase = 'attacking';
                this.time = ATTACK_TIME * 0.6;
            }
        } else {
            this.frame = this.time % ATTACK_TIME > ATTACK_TIME - 0.3 ? 2 : 0;

            if (this.time >= ATTACK_TIME) {
                this.time -= ATTACK_TIME;
                attack(this, this.side);
            }
        }
    }

    // Where a shooter's gun is, in scene pixels
    muzzle() {
        const y = this.spot.y - 18 + this.drop;
        return [this.flip ? this.x + 1 : this.x + 23, y + 9];
    }

    // The sprite, ringed in red while it's a threat, flashing white when hit
    drawSprite(context, frame, x, y) {
        const [sheet, width, height] = this.people ? ['enemies_hd', 48, 64] : ['creatures_hd', 64, 48];

        if (!this.dead) {
            const ring = ringsFor(sheet);
            if (ring) drawFrameHD(context, ring, width, height, frame, x, y, this.flip);
        }

        drawFrameHD(context, sheet, width, height, frame, x, y, this.flip);

        if (this.flashTime > 0) {
            const white = whiteOf(sheet);
            context.globalAlpha = this.flashTime / HIT_TIME;
            if (white) drawFrameHD(context, white, width, height, frame, x, y, this.flip);
            context.globalAlpha = 1;
        }
    }

    draw(context, blink) {
        const frames = this.people ? 5 : 4;
        const base = this.info.art * frames;

        if (this.spot) {
            const y = this.spot.y - 18 + this.drop;

            // Only what's above the bottom of the rock shows
            context.save();
            context.beginPath();
            context.rect(0, 0, WIDTH, this.spot.y + 12);
            context.clip();
            this.drawSprite(context, base + (this.dead ? 2 : this.frame), this.x, y);
            context.restore();

            if (this.phase === 'aiming' && !this.dead && blink) {
                drawFrameHD(context, 'marks_hd', 32, 32, 2, this.x + 4, y - 16);
            }

            return;
        }

        if (this.dead) {
            context.globalAlpha = Math.max(1 - this.time / DOWN_TIME, 0) * 0.5 + 0.5;
            const deadFrame = this.people ? 4 : 3;
            const y = this.info.moves === 'fly' ? this.ground : this.y;
            this.drawSprite(context, base + deadFrame, this.x, y);
            context.globalAlpha = 1;
            return;
        }

        // A shadow on the ground under chargers (smaller and fainter under fliers)
        const flying = this.info.moves === 'fly';
        groundShadow(context, this.x + this.width / 2, (flying ? this.ground : this.y) + this.height - 2,
            this.width * (flying ? 0.22 : 0.34), flying ? 0.22 : 0.38);
        this.drawSprite(context, base + this.frame, this.x, this.y);
    }
}

const HURT_LINES = ['Argh!', "I'm hit!", 'Ow!', 'Dammit!'];

// Plays a fight against a group from fights.js. Returns 'won', 'lost', or 'ran'.
async function battle(state, stage, canvas, hud, group) {
    const scene = new Scene(canvas, hud, state, { stopped: true });
    const bonus = bonuses(state);
    const marks = new Marks();
    const flash = new Flash();
    const queue = [...group.attackers];
    let enemies = [];
    let spawnWait = 1.2;
    let ending = null;
    let endWait = 0;
    let time = 0;
    let tracers = [];

    const setCounters = buildHud(hud, group.title, fights.runLabel, () => {
        if (!ending) {
            audio.play('select');
            ending = 'ran';
            endWait = 0.2;
        }
    });
    const counters = () => setCounters([
        [fights.ammoLabel, state.ammo],
        [fights.leftLabel, queue.length + enemies.filter((enemy) => !enemy.dead).length],
    ]);
    counters();
    scene.showBanner(fights.startText);
    ui.fadeIn();

    const attack = (enemy, side) => {
        if (ending) return;

        const victim = victimFor(state, side);
        const member = state.crew[victim];

        // A shot leaves a streak from the gun to whoever it hit, so you can see where it came from
        if (!side && enemy.spot) {
            const [x, y] = enemy.muzzle();
            tracers.push({ x, y, tx: CREW_X[victim] + randRange(-3, 3), ty: CREW_Y + 12 + randRange(-4, 4), time: TRACER_TIME });
        }
        crew.changeHealth(member, -enemy.info.damage, 'violence');

        if (enemy.info.wagon) state.wagon = Math.max(state.wagon - enemy.info.wagon, 0);

        audio.play(side ? 'hurt' : 'gunshot');
        if (!side) setTimeout(() => audio.play('hurt'), 120);
        flash.start();
        scene.updateHud(state);

        if (member.alive) scene.say(victim, pick(HURT_LINES));

        if (!state.crew[0].alive || crew.living(state) === 0) {
            ending = 'lost';
            endWait = 1.2;
        }
    };

    const trigger = new Trigger(stage, canvas, (x, y) => {
        if (ending) return;

        if (state.ammo < fights.ammoPerShot) {
            audio.play('click');
            scene.showBanner(fights.outOfAmmo);
            ending = 'lost';
            endWait = 1.2;
            return;
        }

        state.ammo -= fights.ammoPerShot;
        audio.play('gunshot');
        const target = closestHit(enemies, x, y, bonus.reach);

        if (target) {
            target.hit(lucky(bonus) ? 2 : 1);
            const [cx, cy] = target.center();
            marks.add(Math.min(Math.max(x, cx - 8), cx + 8), Math.min(Math.max(y, cy - 10), cy + 10), true);
            audio.play('hit');
        } else {
            marks.add(x, y, false);
        }

        counters();
    });

    await new Promise((resolve) => {
        let last = performance.now();

        const frame = (now) => {
            const seconds = Math.min(Math.max((now - last) / 1000, 0), 0.1);
            last = now;
            time += seconds;

            // New attackers join while there's room (and a free rock for shooters)
            spawnWait -= seconds;

            if (!ending && queue.length && spawnWait <= 0 && enemies.filter((enemy) => !enemy.dead).length < group.atOnce) {
                const kind = queue[0];
                const cover = fights.enemies[kind].moves === 'cover';
                const free = COVER.filter((spot) => !enemies.some((enemy) => enemy.spot === spot && !enemy.gone));

                if (!cover || free.length) {
                    queue.shift();
                    enemies.push(new Enemy(kind, cover ? pick(free) : null));
                    spawnWait = randRange(6, 16) / 10;
                    counters();
                }
            }

            for (const enemy of enemies) enemy.update(seconds, bonus, attack);
            enemies = enemies.filter((enemy) => !enemy.gone);

            if (!ending && !queue.length && enemies.every((enemy) => enemy.dead)) {
                ending = 'won';
                endWait = 1;
            }

            if (!ending && state.ammo < fights.ammoPerShot) {
                scene.showBanner(fights.outOfAmmo);
                ending = 'lost';
                endWait = 1.4;
            }

            marks.update(seconds);
            flash.update(seconds);
            scene.update(seconds, 0.4);
            scene.render();

            const context = scene.context;
            const blink = Math.floor(time * 6) % 2 === 0;

            // The scenery darker, most of all the distance, so the attackers on the road stand
            // out against it; and the edges drawn in, the way a fight narrows the eyes
            const backdrop = context.createLinearGradient(0, 0, 0, HEIGHT);
            backdrop.addColorStop(0, 'rgba(24, 16, 22, 0.3)');
            backdrop.addColorStop(0.5, 'rgba(24, 16, 22, 0.26)');
            backdrop.addColorStop(0.62, 'rgba(24, 16, 22, 0.08)');
            backdrop.addColorStop(1, 'rgba(24, 16, 22, 0.04)');
            context.fillStyle = backdrop;
            context.fillRect(0, 0, WIDTH, HEIGHT);
            const edges = context.createRadialGradient(WIDTH / 2, HEIGHT * 0.62, HEIGHT * 0.45, WIDTH / 2, HEIGHT * 0.62, WIDTH * 0.62);
            edges.addColorStop(0, 'rgba(60, 10, 8, 0)');
            edges.addColorStop(1, 'rgba(60, 10, 8, 0.32)');
            context.fillStyle = edges;
            context.fillRect(0, 0, WIDTH, HEIGHT);

            // Shooters hide behind their rocks, so the rocks go on top
            for (const enemy of enemies) if (enemy.spot) enemy.draw(context, blink);
            for (const spot of COVER) drawFrameHD(context, 'cover_hd', 64, 32, spot.art, spot.x, spot.y);
            for (const enemy of enemies) if (!enemy.spot) enemy.draw(context, blink);

            // Tracers and muzzle flares
            for (const tracer of tracers) tracer.time -= seconds;
            tracers = tracers.filter((tracer) => tracer.time > 0);
            for (const tracer of tracers) {
                const fade = tracer.time / TRACER_TIME;
                const glow = context.createRadialGradient(tracer.x, tracer.y, 0, tracer.x, tracer.y, 9);
                glow.addColorStop(0, `rgba(255, 226, 150, ${0.8 * fade})`);
                glow.addColorStop(1, 'rgba(255, 180, 90, 0)');
                context.fillStyle = glow;
                context.fillRect(tracer.x - 9, tracer.y - 9, 18, 18);
                // The streak: a short bright dash partway along the line
                const t = 1 - fade;
                const along = (a) => [tracer.x + (tracer.tx - tracer.x) * a, tracer.y + (tracer.ty - tracer.y) * a];
                const [x0, y0] = along(Math.max(t - 0.25, 0));
                const [x1, y1] = along(Math.min(t + 0.1, 1));
                context.strokeStyle = `rgba(255, 236, 170, ${0.9 * fade + 0.1})`;
                context.lineWidth = 1;
                context.beginPath();
                context.moveTo(x0, y0);
                context.lineTo(x1, y1);
                context.stroke();
            }

            marks.draw(context);
            flash.draw(context);

            if (ending) {
                endWait -= seconds;

                if (endWait <= 0) {
                    resolve();
                    return;
                }
            }

            requestAnimationFrame(frame);
        };

        requestAnimationFrame(frame);
    });

    trigger.stop();
    await ui.fadeOut();
    scene.destroy();
    return ending;
}

// Runs a fight from an event (the name after "fight:"), then shows how it went
export async function fight(state, stage, canvas, hud, name) {
    const group = fights.groups[name];
    const startAmmo = state.ammo;
    const startHealth = state.crew.map((member) => member.health);

    await ui.fadeOut();
    ui.hidePanel();
    const ending = await battle(state, stage, canvas, hud, group);
    const outcome = ending === 'won' ? group.won : group.lost;
    const effects = Object.entries(outcome.effects).map(([stat, value]) => ({ stat, value }));
    const lines = [];

    if (state.ammo !== startAmmo) lines.push(`Ammo −${startAmmo - state.ammo}`);

    state.crew.forEach((member, index) => {
        const lost = startHealth[index] - member.health;

        if (lost > 0) lines.push(`${crew.members[index].name}: ${member.alive ? `health −${lost}` : text.crewDead}`);
    });

    lines.push(...applyEffects(state, effects, crew.pickVictim(state)));

    const body = (ending === 'ran' ? fights.ranText + '\n\n' : '') + outcome.text;
    // The fight's own event picture, where there is one, shown where the fight happened
    const region = state.miles >= rules.vegasMile ? 'vegas' : state.miles >= rules.mojaveMile ? 'mojave' :
        state.miles >= rules.highwayMile ? 'highway' : 'california';
    const picture = pictureNames().includes(name) ? { name, region } : null;
    await ui.pages(ending === 'won' ? fights.wonHeading : fights.lostHeading, body, lines, picture);
    return ending;
}

export const groupNames = Object.keys(fights.groups);
