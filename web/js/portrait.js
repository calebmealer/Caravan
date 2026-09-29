// A crew member's portrait, showing how they're doing: a bandage round the head when
// they're injured, a feverish flush when they're sick, a green cast when the rads are
// getting to them, and a greyer, tired look when their health is low.

import { drawFrame } from './assets.js';
import * as rules from '../data/rules.js';

// What the portrait shows, as a short key, so it's only redrawn when that changes
export const portraitKey = (frame, member) =>
    `${frame}:${member.alive ? [member.injured, member.sick, member.rads >= rules.radsMild, member.health < rules.healthPoor].map(Number).join('') : 'dead'}`;

export function drawCrewPortrait(context, frame, member) {
    context.clearRect(0, 0, 56, 56);
    drawFrame(context, 'portraits_hd', 56, 56, frame, 0, 0);
    if (!member.alive) return;

    const tint = (color) => {
        context.save();
        context.globalCompositeOperation = 'source-atop';
        context.fillStyle = color;
        context.fillRect(0, 0, 56, 56);
        context.restore();
    };

    if (member.health < rules.healthPoor) tint('rgba(40, 40, 60, 0.22)');
    if (member.sick) {
        tint('rgba(160, 190, 110, 0.16)');
        context.fillStyle = 'rgba(200, 230, 255, 0.95)';                       // a bead of sweat
        context.fillRect(37, 15, 1, 2);
        context.fillRect(36, 16, 1, 1);
    }
    if (member.rads >= rules.radsMild) {
        tint('rgba(120, 255, 110, 0.09)');
        context.fillStyle = 'rgba(150, 255, 140, 0.8)';                        // a few glowing specks
        for (const [x, y] of [[21, 30], [34, 36], [26, 12]]) context.fillRect(x, y, 1, 1);
    }
    if (member.injured) {
        // A bandage wrapped round the head, with a spot of blood
        context.fillStyle = 'rgb(226, 218, 200)';
        context.fillRect(17, 13, 22, 3);
        context.fillStyle = 'rgb(190, 180, 164)';
        context.fillRect(17, 15, 22, 1);
        context.fillRect(16, 14, 1, 3);
        context.fillStyle = 'rgb(176, 48, 40)';
        context.fillRect(33, 13, 2, 2);
        context.fillStyle = 'rgb(226, 218, 200)';
        context.fillRect(14, 15, 3, 1);                                        // the tied ends
        context.fillRect(13, 16, 2, 1);
    }
}
