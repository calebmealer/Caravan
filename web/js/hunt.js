// The hunting minigame. Animals cross the scene; tap them to shoot. Dangerous
// ones charge the caravan. The animals and numbers are in data/hunting.js.

import * as hunting from '../data/hunting.js';
import * as rules from '../data/rules.js';
import * as audio from './audio.js';
import * as ui from './ui.js';
import * as crew from './crew.js';
import { drawFrameHD } from './assets.js';
import { Scene, CREW_X, WIDTH } from './scene.js';
import { Flash, Marks, Popups, Trigger, Tracers, bonuses, buildHud, closestHit, groundShadow, lucky, shooterFor } from './shooting.js';
import { fill, pick, rand, randRange } from './util.js';

const LEFT_STOP = 80;
const RIGHT_STOP = 306;
const CORPSE_TIME = 2.5;

class Animal {
    constructor(info) {
        this.info = info;
        this.hits = info.hits;
        this.dead = false;
        this.gone = false;
        this.time = 0;
        this.fleeing = false;
        this.side = rand(2) ? 1 : -1;       // -1 comes from the left

        if (info.dangerous) {
            this.ground = randRange(128, 142);
        } else {
            // Most animals cross out past the caravan, some closer in front
            this.ground = rand(3) ? randRange(96, 116) : randRange(146, 150);
        }

        this.x = this.side < 0 ? -32 : WIDTH;
        this.y = this.ground;
        this.speed = info.speed * randRange(85, 115) / 100;
    }

    get flying() {
        return this.info.art === 4;
    }

    box() {
        return this.dead ? null : [this.x + 2, this.y + 4, this.x + 30, this.y + 22];
    }

    center() {
        return [this.x + 16, this.y + 14];
    }

    hit(amount) {
        this.hits -= amount;

        if (this.hits <= 0) {
            this.dead = true;
            this.time = 0;

            if (this.flying) this.y = this.ground;
        }
    }

    // Moves along; calls attack() when a dangerous animal reaches the crew
    update(seconds, attack) {
        this.time += seconds;

        if (this.dead) {
            if (this.time > CORPSE_TIME) this.gone = true;
            return;
        }

        // Running direction: across the scene, or at the caravan and back out
        const heading = this.fleeing ? this.side : -this.side;
        this.x += heading * this.speed * seconds;

        if (this.flying) this.y = this.ground - 24 + Math.sin(this.time * 5) * 9;

        if (this.info.dangerous && !this.fleeing) {
            const arrived = this.side < 0 ? this.x + 32 >= LEFT_STOP : this.x <= RIGHT_STOP;

            if (arrived) {
                attack(this);
                this.fleeing = true;
                this.attackTime = 0.3;
            }
        }

        if (this.attackTime) this.attackTime = Math.max(this.attackTime - seconds, 0);

        if (this.x < -40 || this.x > WIDTH + 8) this.gone = true;
    }

    draw(context) {
        const base = this.info.art * 4;
        const facingLeft = this.fleeing ? this.side < 0 : this.side > 0;
        let frame = this.attackTime ? 2 : Math.floor(this.time * 8) % 2;

        if (this.dead) {
            frame = 3;
            context.globalAlpha = Math.min((CORPSE_TIME - this.time) * 2, 1);
        }

        const shadowY = (this.flying && !this.dead ? this.ground : this.y) + 22;
        groundShadow(context, this.x + 16, shadowY, this.flying && !this.dead ? 7 : 11, this.flying ? 0.22 : 0.35);
        drawFrameHD(context, 'creatures_hd', 64, 48, base + frame, this.x, this.y, facingLeft);
        context.globalAlpha = 1;
    }
}

// Plays a hunt. Returns { meat, bagged: [names], hurt: [lines] }.
async function play(state, stage, canvas, hud) {
    const scene = new Scene(canvas, hud, state, { stopped: true, weather: true });     // hunting in the day's weather
    const bonus = bonuses(state);
    const marks = new Marks();
    const popups = new Popups();
    const flash = new Flash();
    const region = state.miles >= rules.mojaveMile ? 'mojave' : 'california';
    const kinds = hunting.animals.filter((animal) => animal.where === 'anywhere' || animal.where === region);
    const totalChance = kinds.reduce((sum, animal) => sum + animal.chance, 0);
    const result = { meat: 0, bagged: [], hurt: [] };
    const tracers = new Tracers();
    let animals = [];
    let timeLeft = hunting.huntSeconds;
    let spawnWait = 0.6;
    let done = false;
    let endWait = 0;

    const setCounters = buildHud(hud, hunting.heading);
    let shownSeconds = null;
    const counters = () => (shownSeconds = Math.ceil(timeLeft), setCounters([
        [hunting.timeLabel, Math.ceil(timeLeft)],
        [hunting.ammoLabel, state.ammo],
        [hunting.meatLabel, `${result.meat} lb`],
    ]));
    counters();
    scene.showBanner(hunting.startText);
    ui.fadeIn();

    const pickKind = () => {
        let roll = rand(totalChance);

        for (const kind of kinds) {
            if (roll < kind.chance) return kind;
            roll -= kind.chance;
        }

        return kinds[0];
    };

    const attack = (animal) => {
        if (done) return;                 // the hunt's over: nothing more gets to bite

        const alive = state.crew.map((member, index) => (member.alive ? index : -1)).filter((index) => index >= 0);
        alive.sort((a, b) => (animal.side < 0 ? CREW_X[a] - CREW_X[b] : CREW_X[b] - CREW_X[a]));
        const victim = alive[0] ?? crew.pickVictim(state);
        crew.changeHealth(state.crew[victim], -animal.info.damage, 'violence');
        result.hurt.push(fill(hunting.hurtBy, { name: crew.members[victim].name, animal: animal.info.name.toLowerCase() }));
        audio.play('hurt');
        flash.start();
        scene.updateHud(state);

        if (state.crew[victim].alive) scene.say(victim, pick(['Argh!', 'Get it off!', 'Ow!']));

        if (!state.crew[0].alive || crew.living(state) === 0) {
            done = true;
            endWait = 1.2;
        }
    };

    const trigger = new Trigger(stage, canvas, (x, y) => {
        if (done) return;

        if (state.ammo <= 0) {
            audio.play('click');
            return;
        }

        --state.ammo;
        audio.play('gunshot');
        const target = closestHit(animals, x, y, bonus.reach);

        // Whoever's nearest raises their rifle and fires
        const shooter = shooterFor(state, scene, x);
        if (shooter >= 0) {
            const [mx, my] = scene.aim(shooter, x < CREW_X[shooter] + 8);
            tracers.add(mx, my, x, y);
        }

        if (target) {
            target.hit(lucky(bonus) ? 2 : 1);
            marks.add(x, y, true);
            audio.play('hit');

            if (target.dead) {
                result.meat += target.info.meat;
                result.bagged.push(target.info.name);
                const [cx, cy] = target.center();
                popups.add(cx, cy - 8, `+${target.info.meat} lb`);
            }
        } else {
            marks.add(x, y, false);
        }

        if (state.ammo <= 0) {
            scene.showBanner(hunting.outOfAmmo);
            done = true;
            endWait = 1.5;
        }

        counters();
    });

    await new Promise((resolve) => {
        let last = performance.now();

        const frame = (now) => {
            const seconds = Math.min(Math.max((now - last) / 1000, 0), 0.1);
            last = now;

            if (!done) {
                timeLeft -= seconds;
                spawnWait -= seconds;

                if (spawnWait <= 0 && animals.filter((animal) => !animal.dead).length < hunting.atOnce) {
                    animals.push(new Animal(pickKind()));
                    spawnWait = randRange(hunting.spawnMin * 10, hunting.spawnMax * 10) / 10;
                }

                if (timeLeft <= 0) {
                    timeLeft = 0;
                    done = true;
                    endWait = 1;
                }

                // Only rewrite the counters when the seconds shown change
                if (Math.ceil(timeLeft) !== shownSeconds) counters();
            }

            for (const animal of animals) animal.update(seconds, attack);
            animals = animals.filter((animal) => !animal.gone);

            marks.update(seconds);
            tracers.update(seconds);
            popups.update(seconds);
            flash.update(seconds);
            scene.update(seconds, 0.35);
            scene.render();

            // Farther animals first, so nearer ones pass in front
            const context = scene.context;
            [...animals].sort((a, b) => a.y - b.y).forEach((animal) => animal.draw(context));
            tracers.draw(context);
            marks.draw(context);
            popups.draw(context);
            flash.draw(context);

            if (done) {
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
    return result;
}

// Tallies what was bagged, as "3 geckos and a bighorner"
function baggedList(names) {
    const counts = new Map();

    for (const name of names) counts.set(name, (counts.get(name) || 0) + 1);

    const parts = [...counts].map(([name, n]) => (n === 1 ? `a ${name.toLowerCase()}` : `${n} ${name.toLowerCase()}s`));
    return parts.length > 1 ? `${parts.slice(0, -1).join(', ')} and ${parts[parts.length - 1]}` : parts[0];
}

// A day of hunting. Returns what to tell the player.
export async function hunt(state, stage, canvas, hud) {
    await ui.fadeOut();
    ui.hidePanel();
    const startAmmo = state.ammo;
    const result = await play(state, stage, canvas, hud);
    const kept = Math.min(result.meat, hunting.carryLimit);
    state.food += kept;

    let body = result.bagged.length ? fill(hunting.bagged, { list: baggedList(result.bagged) }) : hunting.nothing;

    if (kept) {
        body += '\n\n' + (result.meat > kept ?
            fill(hunting.tooMuch, { total: result.meat, n: kept }) : fill(hunting.broughtBack, { n: kept }));
    }

    const lines = [...result.hurt];

    if (kept) lines.push(`Food +${kept}`);
    if (state.ammo !== startAmmo) lines.push(`Ammo −${startAmmo - state.ammo}`);

    await ui.pages(hunting.heading, body, lines);
}

export const canHunt = (state) => state.ammo > 0;
