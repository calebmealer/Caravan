// Loads the pictures in assets/img/ and draws frames from sprite sheets.

const IMAGES = [
    'bg_mid_california', 'bg_mid_mojave', 'bg_near_california', 'bg_near_mojave', 'bg_front', 'framing', 'wagon', 'brahmin', 'crew', 'dust', 'landmarks', 'sun_moon',
    'star', 'clouds', 'clouds_big', 'bg_ridge', 'bg_far_mojave', 'bg_far_california', 'fire', 'spark', 'portraits', 'portraits_large', 'hud_icons', 'vault_gear', 'banner_icons', 'logo',
    'enemies', 'creatures', 'cover', 'marks',
];

export const images = {};

export function loadImages() {
    return Promise.all(IMAGES.map((name) => new Promise((resolve) => {
        const image = new Image();
        image.onload = () => resolve();
        image.onerror = () => resolve();
        image.src = `assets/img/${name}.png`;
        images[name] = image;
    })));
}

// Draws one frame of a sprite sheet whose frames are stacked top to bottom
export function drawFrame(context, name, width, height, frame, x, y, flip = false) {
    const image = images[name];

    if (!image || !image.complete) return;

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
