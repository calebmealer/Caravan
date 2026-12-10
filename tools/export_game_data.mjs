// Writes the game's writing and numbers out as JSON, for the Godot version to read.
// The files in web/data/ and events/events.txt stay the ones to edit; run this after
// changing them:   node tools/export_game_data.mjs
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'godot', 'data');
mkdirSync(out, { recursive: true });

const names = ['crew', 'rules', 'text', 'trail', 'store', 'market', 'fights', 'hunting', 'pictures', 'map_route'];
for (const name of names) {
    const module = await import(join(root, 'web', 'data', `${name}.js`));
    writeFileSync(join(out, `${name}.json`), JSON.stringify({ ...module }, null, 1));
}

// The events, already read and checked by the same code the game uses
const { parseEvents } = await import(join(root, 'web', 'js', 'events.js'));
const events = parseEvents(readFileSync(join(root, 'events', 'events.txt'), 'utf8'));
writeFileSync(join(out, 'events.json'), JSON.stringify(events, null, 1));
console.log(`Wrote ${names.length + 1} files to godot/data/ (${events.length} events)`);
