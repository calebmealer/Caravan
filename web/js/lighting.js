// Light through the day: the sky's colors, the haze that fades far-off land into
// the sky, the sun's glow, and how dark and tinted everything gets.
//
// Each key is a moment of the day (0-100, where 0 is midnight-ish and the sun is
// up from about 8 to 76). Colors are [red, green, blue], strengths 0 to 1.
//   skyTop, skyBottom:  the sky at the top of the screen and at the horizon
//   haze:               the color distant land fades into
//   hazeAmount:         how strongly the farthest land fades (nearer land fades less)
//   dark:               how much the land is darkened (night)
//   light, lightAmount: a colored wash over the land (golden or blue light)
//   glow:               how bright the halo around the sun or moon is
//   rays:               light shafts from the sun (low sun only)
//   mist:               a band of mist lying along the foot of the far hills
//   stars:              how visible the stars are

const KEYS = [
    { time: 0, skyTop: [6, 10, 32], skyBottom: [30, 40, 84], haze: [30, 40, 80], hazeAmount: 0.6,
        dark: 0.74, light: [40, 64, 150], lightAmount: 0.2, glow: 0.14, rays: 0, mist: 0.2, stars: 1 },
    { time: 6, skyTop: [36, 42, 100], skyBottom: [214, 128, 116], haze: [168, 118, 132], hazeAmount: 0.6,
        dark: 0.34, light: [120, 90, 150], lightAmount: 0.25, glow: 0.4, rays: 0.3, mist: 0.6, stars: 0.4 },
    { time: 12, skyTop: [84, 128, 188], skyBottom: [250, 200, 150], haze: [236, 196, 164], hazeAmount: 0.55,
        dark: 0.06, light: [255, 196, 140], lightAmount: 0.22, glow: 0.55, rays: 0.8, mist: 0.5, stars: 0 },
    { time: 22, skyTop: [78, 144, 208], skyBottom: [194, 218, 228], haze: [196, 212, 222], hazeAmount: 0.5,
        dark: 0, light: [255, 244, 220], lightAmount: 0.06, glow: 0.3, rays: 0.1, mist: 0.15, stars: 0 },
    { time: 58, skyTop: [78, 144, 208], skyBottom: [200, 220, 226], haze: [200, 212, 218], hazeAmount: 0.5,
        dark: 0, light: [255, 240, 210], lightAmount: 0.08, glow: 0.3, rays: 0.1, mist: 0.1, stars: 0 },
    { time: 67, skyTop: [98, 124, 180], skyBottom: [255, 194, 118], haze: [244, 188, 128], hazeAmount: 0.55,
        dark: 0.06, light: [255, 170, 90], lightAmount: 0.26, glow: 0.65, rays: 1, mist: 0.25, stars: 0 },
    { time: 75, skyTop: [62, 58, 124], skyBottom: [244, 112, 76], haze: [214, 118, 104], hazeAmount: 0.6,
        dark: 0.22, light: [238, 104, 84], lightAmount: 0.3, glow: 0.8, rays: 0.7, mist: 0.35, stars: 0.1 },
    { time: 84, skyTop: [16, 18, 54], skyBottom: [80, 54, 104], haze: [62, 54, 100], hazeAmount: 0.6,
        dark: 0.62, light: [64, 60, 140], lightAmount: 0.24, glow: 0.2, rays: 0, mist: 0.3, stars: 0.8 },
    { time: 100, skyTop: [6, 10, 32], skyBottom: [30, 40, 84], haze: [30, 40, 80], hazeAmount: 0.6,
        dark: 0.74, light: [40, 64, 150], lightAmount: 0.2, glow: 0.14, rays: 0, mist: 0.2, stars: 1 },
];

// Camp: a deep blue night, lit by the fire
export const CAMP = {
    skyTop: [4, 8, 28], skyBottom: [22, 36, 78], haze: [24, 36, 74], hazeAmount: 0.62,
    dark: 0.8, light: [36, 60, 150], lightAmount: 0.18, glow: 0.14, rays: 0, mist: 0.35, stars: 1,
};

// Weather changes the air: dust storms turn everything brown, heat bleaches it
const WEATHER = {
    dust: { haze: [190, 150, 104], hazeAmount: 0.85, sky: 0.7, extra: 0.3 },
    heat: { haze: [240, 226, 190], hazeAmount: 0.6, sky: 0.2, extra: 0.1 },
    rain: { haze: [128, 136, 150], hazeAmount: 0.55, sky: 0.75, extra: 0.16, dim: 0.22 },
    radstorm: { haze: [120, 160, 70], hazeAmount: 0.6, sky: 0.8, extra: 0.2, dim: 0.26 },
};

const mix = (a, b, t) => a + (b - a) * t;
const mixColor = (a, b, t) => a.map((channel, i) => mix(channel, b[i], t));

function blend(from, to, t) {
    const result = {};

    for (const key of Object.keys(from)) {
        if (key === 'time') continue;
        result[key] = Array.isArray(from[key]) ? mixColor(from[key], to[key], t) : mix(from[key], to[key], t);
    }

    return result;
}

// The light at a moment of the day (0-100), with any weather mixed in
export function lightAt(percent, weather) {
    let index = 0;

    while (index < KEYS.length - 2 && KEYS[index + 1].time <= percent) ++index;

    const from = KEYS[index];
    const to = KEYS[index + 1];
    const light = blend(from, to, Math.min(Math.max((percent - from.time) / (to.time - from.time), 0), 1));
    return withWeather(light, weather);
}

export function withWeather(light, weather) {
    const air = WEATHER[weather];

    if (!air) return light;

    return {
        ...light,
        haze: mixColor(light.haze, air.haze, 0.7),
        hazeAmount: Math.max(light.hazeAmount, air.hazeAmount),
        skyTop: mixColor(light.skyTop, air.haze, air.sky * 0.6),
        skyBottom: mixColor(light.skyBottom, air.haze, air.sky),
        extraHaze: air.extra,
        rays: light.rays * (1 - air.sky),
        dark: Math.min(light.dark + (air.dim || 0), 0.9),
        glow: light.glow * (1 - (air.dim || 0) * 3),
        lightAmount: light.lightAmount * (1 - (air.dim || 0) * 2),
    };
}

export const rgba = (color, alpha) => `rgba(${color.map(Math.round).join(',')},${Math.max(0, Math.min(alpha, 1)).toFixed(3)})`;
