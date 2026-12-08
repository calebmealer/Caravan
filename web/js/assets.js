// Loads the pictures in assets/img/ and draws frames from sprite sheets.

const IMAGES = [
    'bg_mid_california', 'bg_mid_mojave', 'bg_near_california', 'bg_near_mojave', 'bg_front', 'framing', 'dust', 'landmarks',
    'star', 'clouds_hd', 'clouds_hd_top', 'clouds_hd_glow_l', 'clouds_hd_glow_r', 'bg_ridge', 'bg_far_mojave', 'bg_far_california', 'spark', 'portraits_hd', 'map', 'hud_icons', 'vault_gear', 'logo',
    'crew_hd', 'wagon_hd', 'wagon_rival_hd', 'props_hd', 'extras_sit_hd', 'brahmin_hd',
    'crew_hd_rim_l', 'crew_hd_rim_r', 'wagon_hd_rim_l', 'wagon_hd_rim_r', 'wagon_glow', 'brahmin_hd_rim_l', 'brahmin_hd_rim_r', 'brahmin_loads_hd', 'brahmin_loads_hd_rim_l', 'brahmin_loads_hd_rim_r', 'fire_hd', 'enemies_hd', 'cover_hd', 'creatures_hd', 'securitron_hd', 'securitron_hd_lights', 'deathclaw_hd', 'deathclaw_hd_lights', 'mrhandy_hd', 'mrhandy_hd_lights', 'sun_moon_hd', 'banner_icons_hd', 'marks_hd',
    'bg_far_vegas', 'bg_mid_vegas', 'bg_far_highway', 'bg_mid_highway', 'bg_near_highway', 'vegas_skyline', 'vegas_skyline_lights', 'welcome_sign', 'welcome_sign_lights',
    'landmark_outpost', 'landmark_baker', 'landmark_baker_lights', 'landmark_primm', 'landmark_primm_lights',
    'landmark_necropolis', 'landmark_necropolis_lights',
    'landmark_shady_sands', 'landmark_shady_sands_lights', 'landmark_hub', 'landmark_hub_lights',
    'landmark_sloan', 'landmark_sloan_lights', 'landmark_goodsprings', 'landmark_goodsprings_lights', 'landmark_novac', 'landmark_novac_lights',
    'landmark_junktown', 'landmark_junktown_lights', 'landmark_dayglow', 'landmark_dayglow_lights', 'landmark_searchlight', 'landmark_searchlight_lights', 'landmark_nipton', 'landmark_nipton_lights',
    'pip_items', 'extras_hd',
];

export const images = {};

// onProgress(loaded, total) is called as each picture arrives
export function loadImages(onProgress = null) {
    let loaded = 0;
    const done = (resolve) => () => {
        onProgress?.(++loaded, IMAGES.length);
        resolve();
    };

    return Promise.all(IMAGES.map((name) => new Promise((resolve) => {
        const image = new Image();
        image.onload = done(resolve);
        image.onerror = done(resolve);
        image.src = `assets/img/${name}.png`;
        images[name] = image;
    })));
}

// Draws one frame of a sprite sheet whose frames are stacked top to bottom
export function drawFrame(context, name, width, height, frame, x, y, flip = false) {
    const image = images[name];

    if (!image || !image.complete || !image.naturalWidth) return;       // not loaded, or failed to

    x = Math.round(x);
    y = Math.round(y);

    if (flip) {
        context.save();
        context.scale(-1, 1);
        context.drawImage(image, 0, frame * height, width, height, -x - width, y, width, height);
        context.restore();
    } else {
        context.drawImage(image, 0, frame * height, width, height, x, y, width, height);
    }
}

// Draws a frame from a sheet drawn at the finer resolution: the frame is
// width x height in the picture and fills half that in the layout.
// `name` can also be a canvas, for a sprite that's been prepared first
export function drawFrameHD(context, name, width, height, frame, x, y, flip = false) {
    const image = typeof name === 'string' ? images[name] : name;

    if (!image || image.complete === false || image.naturalWidth === 0) return;

    x = Math.round(x * 2) / 2;
    y = Math.round(y * 2) / 2;

    if (flip) {
        context.save();
        context.scale(-1, 1);
        context.drawImage(image, 0, frame * height, width, height, -x - width / 2, y, width / 2, height / 2);
        context.restore();
    } else {
        context.drawImage(image, 0, frame * height, width, height, x, y, width / 2, height / 2);
    }
}
