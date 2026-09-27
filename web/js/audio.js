// Music and sound effects, played through the Web Audio API.
// Phones only allow sound after the player taps something, so unlock() is
// called from the first tap.

import * as rules from '../data/rules.js';

const SOUNDS = ['blip', 'select', 'caps', 'gunshot', 'alert', 'geiger', 'toll', 'arrive', 'victory', 'hit', 'hurt', 'click', 'thunder'];
const LOOPS = ['rain'];
const SONGS = ['campfire', 'long15'];

let context = null;
let musicGain = null;
let soundGain = null;
const buffers = {};
let currentSong = null;
let currentSource = null;
let wantedSong = null;
let ambienceSource = null;
let ambienceGain = null;
let currentAmbience = null;
let wantedAmbience = null;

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
    Promise.all(LOOPS.map((name) => load(name, 'wav'))).then(() => {
        if (wantedAmbience) ambience(wantedAmbience);
    });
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

// A sound that loops quietly under everything, like rain: 'rain', or null to
// fade it out. Asking for the one already playing does nothing.
export function ambience(name) {
    wantedAmbience = name;

    if (!context || name === currentAmbience) return;

    if (ambienceSource) {
        const [source, gain] = [ambienceSource, ambienceGain];
        gain.gain.setTargetAtTime(0, context.currentTime, 0.3);
        setTimeout(() => {
            try {
                source.stop();
            } catch (error) {
                // Already stopped
            }
        }, 1500);
        ambienceSource = null;
    }

    currentAmbience = null;

    if (!name || !buffers[name]) return;

    ambienceGain = context.createGain();
    ambienceGain.gain.value = 0;
    ambienceGain.gain.setTargetAtTime(rules.ambienceVolume / 100, context.currentTime, 0.6);
    ambienceGain.connect(soundGain);
    ambienceSource = context.createBufferSource();
    ambienceSource.buffer = buffers[name];
    ambienceSource.loop = true;
    ambienceSource.connect(ambienceGain);
    ambienceSource.start();
    currentAmbience = name;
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
