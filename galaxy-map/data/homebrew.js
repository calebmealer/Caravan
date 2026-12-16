/*
  YOUR HOMEBREW
  =============
  Your own places, your corrections to canon positions, and your notes on canon worlds.

  You don't need to edit this by hand. Add and edit places on the map itself: they are
  kept in your browser. To make them permanent (or move them to another device), press
  "Save & share" on the map, copy the text, and paste it over everything below this
  comment. Anything here shows up for everyone who opens the map.

  Each place has the same fields as in canon.js (id, name, x, y, kind, side, tier, r), except
  that tier is its prominence from 1 to 10 (1 = always shown, 10 = only very close), plus:
    notes   your write-up; blank lines start new paragraphs
    tags    words to search by, separated by commas
    in      (optional) id of one of your regions: the place shows only once you zoom into it
    tithe   (optional) its tithe grade, shown on the record
    img     (optional) pictures: [{"src": "data/img/file.jpg", "caption": "..."}]

  prominence  your prominence (1-10) for canon places, by id: {"cadia": 3}
  promScale   10: says prominence runs 1-10 (older files without it used 1-5 and are converted)
  routes   optional lines between your places: [fromId, toId, label]

  Below: the Castellan Subsector, from the Castellan Subsector Illustrated Lore Packet
  (consolidated edition, round CXII).
*/
window.HOMEBREW = {
  "places": [
    {
      "id": "hb-castellan-subsector",
      "name": "Castellan Subsector",
      "x": 20450,
      "y": -8650,
      "kind": "Region",
      "side": "Imperium",
      "tier": 1,
      "tags": "Castellan, subsector, Covenant, Imperium Nihilus, Ultima",
      "notes": "A homebrew subsector in northern Segmentum Ultima, inside the Imperium Nihilus: east of Baal and north-west of Kar Duniash. The packet uses that broad region, not a surveyed boundary.\n\nSix systems: Kresaro, Castellan, Auclair, Demeter, Renaia and the lost Pale Shroud. 30 inhabited sites survive. The real subsector is about 20 light-years across; on this map the systems are spread out so they can be read, and the spacing is schematic.\n\nGovernment: the Defensive Covenant, founded in the Great Crusade to guard the Castellan Gate and the installation that became Diadem's Light. A Subsector Governor elected by the planetary governors; a Covenant council deciding by simple majority; a Lord General who coordinates agreed campaigns. The Covenant is not a breakaway state. It seeks recognition and will acknowledge Dante's authority once reliable contact allows.\n\nForces: the Adeptus Castellum (Wardens of the Path, Knights of the Falling Star, Sons of the Frost), the Castellan Drop Troops, the Order of the Concord Eternal, the regional Imperial Navy command, and the Adeptus Astra Telepathica.\n\nSymbol: the Beacon of Unity, a four-point light ringed by six marks for the six systems.\n\nHistory in brief: a Dark Age warp gate; Age of Strife warlord defeated by the Five Houses with an Imperial Fists expedition in the Great Crusade; a Heresy siege by Mortarion-loyal Death Guard; then the Reclamation War after the Great Rift, ending in Imperial victory and the loss of Sepulcher, now the Pale Shroud.\n\nComing: a T'au Fifth Sphere expedition probing frontier routes near Castellan's Reach.",
      "r": 1250,
      "img": [
        {
          "src": "data/img/beacon.jpg",
          "caption": "The Beacon of Unity: four-point light, six marks for the six systems"
        }
      ]
    },
    {
      "id": "hb-kresaro",
      "name": "Kresaro",
      "x": 20550,
      "y": -8550,
      "kind": "Fortress world",
      "side": "Imperium",
      "tier": 1,
      "tags": "Castellan, capital, Navigator, Navy, shipyards, Iovaris, Diadem's Light",
      "notes": "System I. Administrative capital of the Castellan Subsector and a Fortress World. A fortified enclave of an ancient Navigator House; final assembly yards for the Navy.\n\nIovaris, a gas giant, has inhabited moons II to VII; Iovaris II is the regional Naval headquarters. Diadem's Light orbits Iovaris. Portaire is the commercial world, Roselle a civilised world, and there is an inhabited asteroid belt.\n\nHub of the subsector's routes: to Castellan, Auclair and Renaia.\n\nDuring the Reclamation War, Kresaro endured siege and blockade after the Lords of Rime took the Gate.",
      "img": [
        {
          "src": "data/img/kresaro.jpg",
          "caption": "System I: Kresaro and the Iovaris orbital system"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-diadems-light",
      "name": "Diadem's Light",
      "x": 20550,
      "y": -8390,
      "kind": "Station",
      "side": "Imperium",
      "tier": 7,
      "tags": "Castellan, Astra Telepathica, beacon, Wardens of the Path, Iovaris",
      "notes": "A fortified orbital station around Iovaris (not a moon). Dark Age machinery, psychic choirs and natural warp phenomena give a local navigational beacon and stronger astropathic links. Highly effective inside Castellan, conditionally useful across the sector, intermittently detectable farther away. It does not replace Navigators or the Astronomican.\n\nIt needs trained operators and permanent psychic sacrifice. Since the Rift cut off external deliveries, a regional collection programme keeps it running; local training cannot replicate Soul Binding.\n\nRun by the Astra Telepathica; the Wardens of the Path keep a rotating garrison (one tenth of the Chapter); the Navy guards the system. It went dark when the Rift opened and was restored during the Reclamation War.",
      "img": [
        {
          "src": "data/img/kresaro.jpg",
          "caption": "Diadem’s Light in the Iovaris orbital system"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-castellan",
      "name": "Castellan",
      "x": 19950,
      "y": -8350,
      "kind": "Fortress world",
      "side": "Imperium",
      "tier": 1,
      "tags": "Castellan, Drop Troops, entrance, Gate, Knights of the Falling Star",
      "notes": "System II. The entrance system: border fortress and birthplace of the Castellan Drop Troops. Castellan is the principal Fortress World, a deeply religious military society and the regiments' homeland.\n\nOther sites: Castellan's Redoubt (garrison world), Castellan Secundus (transit moon), Castellan's Rest (shrine world and pilgrimage site; its saint is still to be decided), Castellan's Crown (a heavily modified Ramilies-class star fort from the Great Crusade, guarding the Gate) and the Castellan Gate itself.\n\nTraffic is screened, quarantined and resettled here. The Knights of the Falling Star support rapid response.\n\nCastellan Drop Troops: six principal regiments of 5,000 (1st and 2nd ancient, 3rd and 4th reconstituted, 5th and 6th raised since the Rift). Grav-chute and Valkyrie insertion; matte ivory carapace with china-style floral artwork, olive fatigues, antique gold; each battalion carries a flower (rose, dahlia, forget-me-not, tulip, chrysanthemum, sweet pea). Left shoulder: the gold Flowering Bastion over the regiment number.",
      "img": [
        {
          "src": "data/img/castellan.jpg",
          "caption": "System II: Castellan"
        },
        {
          "src": "data/img/drop-troops.jpg",
          "caption": "Castellan Drop Troops: regimental markings"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-castellan-gate",
      "name": "Castellan Gate",
      "x": 19800,
      "y": -8150,
      "kind": "Station",
      "side": "Imperium",
      "tier": 5,
      "tags": "Castellan, warp gate, Dark Age, Castellan's Crown",
      "notes": "An ancient, permanent, human-built warp gate from before the Imperium. Its external terminus is Castellan's Reach. The Great Crusade expedition that found it gave it its name and built the star fort Castellan's Crown to guard it.\n\nDeath Guard besieged it late in the Heresy. In the Reclamation War the Lords of Rime came through and seized it; the Knights of the Falling Star led the counteroffensive that took it back and banished the Daemon Prince.",
      "img": [
        {
          "src": "data/img/castellan.jpg",
          "caption": "The Castellan Gate and Castellan’s Crown"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-castellans-reach",
      "name": "Castellan's Reach",
      "x": 19050,
      "y": -8900,
      "kind": "Station",
      "side": "Contested",
      "tier": 7,
      "tags": "Castellan, gate terminus, frontier, T'au",
      "notes": "The external terminus of the Castellan Gate. Secured at the Castellan end after the Reclamation War, but the Reach itself remains contested.\n\nFuture story: an Imperial flotilla carrying psykers meant for Castellan is intercepted by a T'au Fifth Sphere force. One escort flees to the Reach and warns the Wardens of the Path, who demand the psykers' release and win it after a limited clash.\n\nPlacement on this map is a guess: the packet does not say where the terminus lies.",
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-auclair",
      "name": "Auclair",
      "x": 21000,
      "y": -8150,
      "kind": "Knight world",
      "side": "Imperium",
      "tier": 3,
      "tags": "Castellan, Knights, Concord Eternal, Khvost-7, Mechanicus, foundries",
      "notes": "System III. Knightly bastion, forge world and naval foundries. Auclair is the ancestral Knight World of the Five Houses of the Order of the Concord Eternal (\"Our Oath Endures\"): D'Ormont (mountains, charcoal), D'Auremont (plains, crimson), D'Orselain (woodlands, forest green), D'Orive (riverlands, mulberry) and D'Avray (coast, marine blue). About 50 to 75 Knights, mostly Questoris, plus Armiger Bondsmen. Full Knights swear their oath at Concord Keep.\n\nKhvost-7 is a volcanic forge world (the seventh planet) with Skitarii and Sacristans; it builds Questoris and Armiger suits and services visiting Titans, but has no Titan Legion. Kovic (hulls and components) and Boyev (propulsion and reactors) are industrial worlds; Mosin is Kovic's support moon; Nagant is a mining world; Karov is an asteroid colony with naval drydocks.\n\nAuclair is the only established approach to Demeter.",
      "img": [
        {
          "src": "data/img/auclair.jpg",
          "caption": "System III: Auclair"
        },
        {
          "src": "data/img/knights.jpg",
          "caption": "Order of the Concord Eternal: Questoris heraldry of the Five Houses"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-demeter",
      "name": "Demeter",
      "x": 21450,
      "y": -7800,
      "kind": "Agri world",
      "side": "Imperium",
      "tier": 5,
      "tags": "Castellan, agriculture, breadbasket",
      "notes": "System IV. The agricultural heartland behind Auclair's defensive bottleneck. Persephone (main crop world), Despoena (fertile agri-world), Arion (intensive cultivation), Demeter and Plutus (pastoral worlds), Glaucus (oceanic agri-world) and Iacchus (Glaucus's industrial support moon).\n\nLivestock includes Terran-descended, domesticated native and gene-adapted species. Largely spared direct attack in the Reclamation War, but hit by shortages and military requisitions. The Knight Houses hold its protection as a sacred duty.",
      "img": [
        {
          "src": "data/img/demeter.jpg",
          "caption": "System IV: Demeter"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-renaia",
      "name": "Renaia",
      "x": 20800,
      "y": -9250,
      "kind": "Death world",
      "side": "Imperium",
      "tier": 3,
      "tags": "Castellan, Sons of the Frost, ice, Renoir, frontier",
      "notes": "System V. An ice-bound death world and home of the Sons of the Frost, whose fortress-monastery is built from the wrecks of two loyalist battle barges lost here in the Heresy. Natives live in self-governing underground settlements under the Chapter's protection.\n\nRenoir, its moon, holds Astra Telepathica stations that watch the Pale Shroud. Renaia is the only established approach to the Shroud, and the intermittent route is the Lords of Rime's main avenue of attack. It repelled their assault before serious corruption took hold.\n\nSons of the Frost: Third Founding (M32), descended from loyal Imperial Fists and loyal Death Guard who fought together in the Heresy. The two gene-seed lines are kept separate, and only senior officers and Apothecaries know the truth. Ivory armour with steel-blue shoulders; badge a fist with a snowflake. Entirely Firstborn for now.",
      "img": [
        {
          "src": "data/img/renaia.jpg",
          "caption": "System V: Renaia"
        },
        {
          "src": "data/img/astartes.jpg",
          "caption": "Adeptus Castellum heraldry: Wardens of the Path, Knights of the Falling Star, Sons of the Frost"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-pale-shroud",
      "name": "The Pale Shroud",
      "x": 21250,
      "y": -9800,
      "kind": "Warp storm",
      "side": "Chaos",
      "tier": 5,
      "tags": "Castellan, lost system, Sepulcher, Lords of Rime, warp storm",
      "notes": "System VI, formerly Sepulcher. A localised warp storm swallowed it during the Reclamation War. Its three former inhabited bodies, Sepulcher (frontier colony), Cairn (mining world) and Cist (Cairn's support moon), are all lost to Imperial control. Observers on Renoir report contradictory states: destroyed, corrupted, or strangely intact.\n\nThe Lords of Rime shelter their fleet inside it and build temporary camps when parts of realspace open. Earlier names Peregrine, Roost and System IX are superseded.",
      "r": 280,
      "img": [
        {
          "src": "data/img/pale-shroud.jpg",
          "caption": "System VI: the Pale Shroud"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-lords-of-rime",
      "name": "Lords of Rime",
      "x": 21350,
      "y": -9650,
      "kind": "Fleet",
      "side": "Chaos",
      "tier": 9,
      "tags": "Castellan, Death Guard, Nurgle, traitor, Daemon Prince",
      "notes": "A largely autonomous Death Guard warband, descended from the Heresy-era detachment sent to destroy the loyalist Death Guard and seize Castellan's Gate. Their commander, now a Daemon Prince of Nurgle (working description: the Entombed Warlord, six-legged and insectoid, with an executioner's greatsword), knows the Sons of the Frost's hidden origin and wants to corrupt their Mortarion-line brothers and make Renaia a frozen Plague World.\n\nTheir corruption is a cold of necrosis, frostbite and preserved decay. Frost-white armour, glacial-slate shoulder and cloth; three cracked rings as the warband device. The Daemon Prince was banished at the end of the Reclamation War and has not returned.",
      "img": [
        {
          "src": "data/img/lords-of-rime.jpg",
          "caption": "Lords of Rime: Frostbound armour"
        }
      ],
      "in": "hb-castellan-subsector"
    },
    {
      "id": "hb-castellans-rest",
      "name": "Castellan's Rest",
      "x": 19830,
      "y": -8480,
      "kind": "Shrine world",
      "side": "Imperium",
      "tier": 7,
      "in": "hb-castellan-subsector",
      "tags": "Castellan, shrine, pilgrimage, relics, saint",
      "notes": "A Shrine World in the Castellan system and the subsector's pilgrimage destination. It commemorates sacred history and keeps relics.\n\nThe saint it honours, and their life, are still to be decided.",
      "img": [
        {
          "src": "data/img/castellan.jpg",
          "caption": "System II: Castellan, with Castellan's Rest"
        }
      ]
    },
    {
      "id": "hb-concord-keep",
      "name": "Concord Keep",
      "x": 21140,
      "y": -8210,
      "kind": "Other",
      "side": "Imperium",
      "tier": 7,
      "in": "hb-castellan-subsector",
      "tags": "Castellan, Auclair, Knights, Concord Eternal, oath",
      "notes": "The keep on Auclair where the Five Houses swore the original oath of the Concord Eternal, in their Age of Strife civil war against the regional warlord.\n\nEvery full Knight of the Order still swears membership here after the Ritual of Becoming, before representatives of all five Houses, in a shared religious celebration. Motto: \"Our Oath Endures\".",
      "img": [
        {
          "src": "data/img/knights.jpg",
          "caption": "Order of the Concord Eternal: Questoris heraldry of the Five Houses"
        }
      ]
    }
  ],
  "routes": [
    [
      "hb-castellan",
      "hb-kresaro",
      "Castellan – Kresaro"
    ],
    [
      "hb-kresaro",
      "hb-auclair",
      "Kresaro – Auclair"
    ],
    [
      "hb-auclair",
      "hb-demeter",
      "Auclair – Demeter"
    ],
    [
      "hb-kresaro",
      "hb-renaia",
      "Kresaro – Renaia"
    ],
    [
      "hb-renaia",
      "hb-pale-shroud",
      "Intermittent passage"
    ],
    [
      "hb-castellan-gate",
      "hb-castellans-reach",
      "Castellan Gate"
    ]
  ],
  "moved": {},
  "notes": {},
  "promScale": 10
};
