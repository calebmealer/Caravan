/*
 * TRADE GOODS
 *
 * The cargo your caravan can buy in one town and sell in another. Each town's
 * prices are in trail.js, listed in the same order as the goods here.
 */

// Odd finds that only sell on the Strip: each is paid for at New Vegas if the journey
// remembers picking it up (a memory set in events.txt with "sets:").
export const curios = [
    { memory: "saucer_cells", name: "Glowing power cells", caps: 150 },
];

export const goods = [
    { name: "Brahmin hides", description: "Tanned hides from the NCR ranches. Cheap out west, prized in Vegas." },
    { name: "Medicine", description: "Doctor's bags and healing powder. The army pays well for it." },
    { name: "Scrap metal", description: "Salvage by the crate. Every town needs it, none pay much." },
    { name: "Pre-War books", description: "Rare and fragile. The rich on the Strip collect them." },
    { name: "Moonshine", description: "Rotgut from the Hub's stills. Goes down easy in the Mojave." },
];
