/*
 * SUPPLIES FOR SALE
 *
 * What the supply stores sell, in every town. Each town sets its own price
 * level in trail.js.
 *
 * Each item has:
 *   name    shown in the list (keep it short)
 *   unit    shown after the amount, like "lb" (can be "")
 *   bundle  how many you get per purchase
 *   price   caps per bundle, before your Charisma discount
 *   tip     shown while the item is picked
 *   stock   which supply it adds to (leave these as they are)
 */

export const items = [
    { name: "Brahmin", unit: "", bundle: 1, price: 60, tip: "Brahmin pull the wagon. With fewer than three, you'll crawl.", stock: "brahmin" },
    { name: "Food", unit: "lb", bundle: 10, price: 10, tip: "Each person eats 1 to 3 lb a day, depending on rations.", stock: "food" },
    { name: "Water", unit: "btl", bundle: 5, price: 5, tip: "One bottle per person each day. More at a grueling pace.", stock: "water" },
    { name: "Spare parts", unit: "", bundle: 1, price: 25, tip: "Wheels crack and axles snap. Parts keep you rolling.", stock: "parts" },
    { name: "Ammo", unit: "rds", bundle: 20, price: 15, tip: "Raiders don't negotiate. Well, not often.", stock: "ammo" },
    { name: "Stimpaks", unit: "", bundle: 1, price: 50, tip: "Patches up your crew on the road. Worth every cap.", stock: "stimpaks" },
    { name: "RadAway", unit: "", bundle: 1, price: 40, tip: "Flushes out radiation. The Mojave has hot spots.", stock: "radaway" },
];
