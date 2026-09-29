// What hunting and fights share: turning taps into shots, hit sparks and dust
// puffs, the crew's S.P.E.C.I.A.L. bonuses, and the minigame HUD.

import * as rules from '../data/rules.js';
import * as fights from '../data/fights.js';
import * as crew from './crew.js';
import { drawFrameHD } from './assets.js';
import { HEIGHT, WIDTH } from './scene.js';
import { escapeHtml, rand } from './util.js';

const best = (state, stat) => crew.members[crew.bestAt(state, stat)].special[stat] - rules.specialAverage;

// Bonuses from the crew's best Perception, Agility, and Luck
export function bonuses(state) {
    return {
        reach: Math.max(best(state, crew.PERCEPTION) * fights.perceptionReach, 0) + 3,
        aim: Math.max(best(state, crew.AGILITY) * fights.agilityAim, 0),
        double: Math.max((best(state, crew.LUCK) + rules.specialAverage) * fights.luckDouble, 0),
    };
}

// Whether a shot counts twice, going by Luck
export const lucky = (bonus) => rand(100) < bonus.double;

// Listens for taps on the stage and hands them over in game pixels
export class Trigger {
    constructor(stage, canvas, onShot) {
        this.stage = stage;
        this.handler = (event) => {
            if (event.target.closest('button')) return;

            const rect = canvas.getBoundingClientRect();
            onShot((event.clientX - rect.left) * WIDTH / rect.width, (event.clientY - rect.top) * HEIGHT / rect.height);
        };
        stage.addEventListener('pointerdown', this.handler);
    }

    stop() {
        this.stage.removeEventListener('pointerdown', this.handler);
    }
}

// Sparks where shots hit, puffs where they miss
export class Marks {
    constructor() {
        this.marks = [];
    }

    add(x, y, hit) {
        this.marks.push({ x, y, frame: hit ? 0 : 1, time: hit ? 0.22 : 0.4, life: hit ? 0.22 : 0.4 });
    }

    update(seconds) {
        for (const mark of this.marks) mark.time -= seconds;
        this.marks = this.marks.filter((mark) => mark.time > 0);
    }

    draw(context) {
        // Each mark flares and fades: sparks shrink away, dust drifts up as it thins
        for (const mark of this.marks) {
            const t = 1 - mark.time / mark.life;
            context.globalAlpha = Math.min(1, (1 - t) * 1.6);
            drawFrameHD(context, 'marks_hd', 32, 32, mark.frame, mark.x - 8, mark.y - 8 - (mark.frame === 1 ? t * 4 : 0));
        }
        context.globalAlpha = 1;
    }
}

// Words that float up off something and fade: "+12 lb" over an animal you bagged
export class Popups {
    constructor() {
        this.popups = [];
    }

    add(x, y, words, color = '#ffe08a') {
        this.popups.push({ x, y, words, color, time: 0 });
    }

    update(seconds) {
        for (const popup of this.popups) popup.time += seconds;
        this.popups = this.popups.filter((popup) => popup.time < 1.3);
    }

    draw(context) {
        context.save();
        context.font = "10px 'VT323', ui-monospace, monospace";
        context.textAlign = 'center';
        context.textBaseline = 'middle';
        for (const popup of this.popups) {
            const t = popup.time / 1.3;
            const y = popup.y - 14 * Math.sqrt(t);
            context.globalAlpha = t < 0.7 ? 1 : 1 - (t - 0.7) / 0.3;
            context.lineWidth = 2;
            context.strokeStyle = 'rgba(20, 14, 10, 0.9)';
            context.strokeText(popup.words, popup.x, y);
            context.fillStyle = popup.color;
            context.fillText(popup.words, popup.x, y);
        }
        context.restore();
    }
}

// A red flash over the scene when someone gets hurt
export class Flash {
    constructor() {
        this.time = 0;
    }

    start() {
        this.time = 0.3;
    }

    update(seconds) {
        this.time = Math.max(this.time - seconds, 0);
    }

    draw(context) {
        if (!this.time) return;

        context.fillStyle = `rgba(232, 72, 56, ${this.time})`;
        context.fillRect(0, 0, WIDTH, HEIGHT);
    }
}

// The title and counters along the top, and an optional button
export function buildHud(hud, title, buttonLabel, onButton) {
    const left = document.createElement('div');
    left.className = 'hud-box game-title';
    left.innerHTML = `<div class="hud-cell"><div class="hud-big">${escapeHtml(title)}</div></div>`;
    hud.appendChild(left);

    const right = document.createElement('div');
    right.className = 'hud-box game-counters';
    hud.appendChild(right);

    if (buttonLabel) {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'hud-button';
        button.textContent = buttonLabel;
        button.addEventListener('click', (event) => {
            event.stopPropagation();
            onButton();
        });
        hud.appendChild(button);
    }

    return (counters) => {
        right.innerHTML = counters.map(([label, value]) =>
            `<div class="hud-cell"><div class="hud-lines"><div class="hud-small">${escapeHtml(label)}</div>` +
            `<div class="hud-value">${escapeHtml(String(value))}</div></div></div>`).join('');
    };
}

// Picks the target closest to a tap, among those whose box it lands in
export function closestHit(targets, x, y, reach) {
    let found = null;
    let distance = Infinity;

    for (const target of targets) {
        const box = target.box();

        if (!box) continue;

        const [left, top, right, bottom] = box;

        if (x < left - reach || x > right + reach || y < top - reach || y > bottom + reach) continue;

        const d = Math.hypot(x - (left + right) / 2, y - (top + bottom) / 2);

        if (d < distance) {
            distance = d;
            found = target;
        }
    }

    return found;
}

// A soft shadow under someone standing on the ground, so they stand out from it
export function groundShadow(context, cx, y, halfWidth, strength = 0.38) {
    context.fillStyle = `rgba(24, 16, 18, ${strength})`;
    context.beginPath();
    context.ellipse(cx, y, halfWidth, 1.8, 0, 0, Math.PI * 2);
    context.fill();
}
