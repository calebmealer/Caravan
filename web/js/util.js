// Small helpers used all over the game.

export const rand = (limit) => Math.floor(Math.random() * limit);
export const randRange = (minimum, limit) => minimum + rand(limit - minimum);
export const roll = (percent) => rand(100) < percent;
export const clamp = (value, low, high) => Math.max(low, Math.min(high, value));
export const pick = (list) => list[rand(list.length)];

// "Hello {name}" with { name: "Juno" } -> "Hello Juno"
export function fill(template, values) {
    return template.replace(/\{(\w+)\}/g, (match, key) => (key in values ? values[key] : match));
}

export const withName = (text, name) => text.split('{name}').join(name);

export function escapeHtml(text) {
    return String(text).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
}

// Text with \n\n paragraph breaks and \n line breaks, as HTML
export function paragraphs(text) {
    return String(text).split(/\n\n+/).map((paragraph) =>
        '<p>' + escapeHtml(paragraph).replace(/\n/g, '<br>') + '</p>').join('');
}

export const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
