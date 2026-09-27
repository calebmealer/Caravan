// Music and sound effects, played through the Web Audio API.
// Phones only allow sound after the player taps something, so unlock() is
// called from the first tap.

import * as rules from '../data/rules.js';

const SOUNDS = ['blip', 'select', 'caps', 'gunshot', 'alert', 'geiger', 'toll', 'arrive', 'victory', 'hit', 'hurt', 'click'];
const SONGS = ['campfire', 'long15'];

let context = null;
let musicGain = null;
let soundGain = null;
const buffers = {};
let currentSong = null;
let currentSource = null;
let wantedSong = null;

async function load(name, extension) {
    try {
        const response = await fetch(`assets/audio/${name}.${extension}`);
        const data = await response.arrayBuffer();
        buffers[name] = await new Promise((resolve, reject) => context.decodeAudioData(data, resolve, reject));
    } catch (error) {
        // A sound that won't load just stays silent
    }
}

// Starts audio after the first tap, and loads everything in the background
export function unlock() {
    if (context) {
        // iOS can also leave it 'interrupted' after a call or switching apps
        if (context.state !== 'running') context.resume().catch(() => {});
        return;
    }

    const AudioContext = window.AudioContext || window.webkitAudioContext;

    if (!AudioContext) return;

    context = new AudioContext();
    musicGain = context.createGain();
    musicGain.gain.value = rules.musicVolume / 100;
    musicGain.connect(context.destination);
    soundGain = context.createGain();
    soundGain.gain.value = rules.soundVolume / 100;
    soundGain.connect(context.destination);

    SOUNDS.forEach((name) => load(name, 'wav'));
    Promise.all(SONGS.map((name) => load(name, 'mp3'))).then(() => {
        if (wantedSong) music(wantedSong);
    });
}

export function play(name) {
    if (!context || !buffers[name]) return;

    const source = context.createBufferSource();
    source.buffer = buffers[name];
    source.connect(soundGain);
    source.start();
}

// 'campfire', 'long15', or null for silence. Asking for the song that's
// already playing does nothing.
export function music(name) {
    wantedSong = name;

    if (!context || name === currentSong && currentSource) return;

    if (currentSource) {
        currentSource.stop();
        currentSource = null;
        currentSong = null;
    }

    if (!name || !buffers[name]) return;

    currentSource = context.createBufferSource();
    currentSource.buffer = buffers[name];
    currentSource.loop = true;
    currentSource.connect(musicGain);
    currentSource.start();
    currentSong = name;
}
