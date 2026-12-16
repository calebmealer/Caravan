/*
  CANON PLACES
  ============
  The well-known worlds, regions and warp storms drawn on the map. Your own places
  go in homebrew.js, not here.

  Positions are a fan's rough placement, not a copy of any official map. If one sits
  in the wrong spot for your campaign, open it on the map, press "Move" and click where
  it belongs; that is saved as your correction without changing this file.

  Coordinates are light-years. The galactic core is at x 0, y 0. Negative x is west,
  positive x is east, negative y is north (up on the map), positive y is south.
  The galaxy is about 100,000 light-years across, so the rim is roughly 50,000 out.

  Each place:
    id      a short unique name, letters and dashes only (never change it once used:
            your notes and corrections are stored against it)
    name    shown on the map
    x, y    position in light-years
    kind    one of: Throne world, Hive world, Forge world, Fortress world, Death world,
            Feral world, Agri world, Shrine world, Civilised world, Xenos world,
            Daemon world, Dead world, Craftworld, Station, Warp storm, Region, Other
    side    who holds it: Imperium, Adeptus Mechanicus, Chaos, Aeldari, Drukhari, Orks,
            Necrons, T'au, Tyranids, Unaligned, Contested
    tier    1 = always labelled, 2 = labelled once you zoom in a little, 3 = only up close
    r       for a Region or Warp storm: its radius in light-years
    note    a line or two about it
*/
window.CANON = [
  { id: "terra", name: "Terra", x: -16000, y: 6000, kind: "Throne world", side: "Imperium", tier: 1,
    note: "Cradle of humanity and seat of the Emperor on the Golden Throne. The Astronomican shines out from here across the galaxy." },
  { id: "mars", name: "Mars", x: -15550, y: 6450, kind: "Forge world", side: "Adeptus Mechanicus", tier: 2,
    note: "The Red Planet, first and greatest of the forge worlds, and heart of the Cult Mechanicus. Shares the Sol system with Terra." },
  { id: "necromunda", name: "Necromunda", x: -13200, y: 3200, kind: "Hive world", side: "Imperium", tier: 2,
    note: "A polluted hive world of towering city-stacks, famous for its gang wars and for the regiments it tithes." },
  { id: "armageddon", name: "Armageddon", x: -11500, y: -2400, kind: "Hive world", side: "Imperium", tier: 1,
    note: "An industrial hive world fought over in three great wars against the Orks. Its ash wastes and jungles still crawl with greenskins." },
  { id: "cadia", name: "Cadia", x: -19300, y: -19300, kind: "Fortress world", side: "Imperium", tier: 1,
    note: "The fortress world that guarded the Cadian Gate out of the Eye of Terror for ten thousand years, until it fell in the Thirteenth Black Crusade and the Great Rift tore open." },
  { id: "belis-corona", name: "Belis Corona", x: -16400, y: -21600, kind: "Fortress world", side: "Imperium", tier: 3,
    note: "A naval staging world near the Cadian Gate." },
  { id: "agripinaa", name: "Agripinaa", x: -22300, y: -15400, kind: "Forge world", side: "Adeptus Mechanicus", tier: 3,
    note: "A forge world close to the Eye of Terror, long besieged by what comes out of it." },
  { id: "cypra-mundi", name: "Cypra Mundi", x: -17000, y: -29000, kind: "Fortress world", side: "Imperium", tier: 2,
    note: "Fleet base of the Segmentum Obscurus." },
  { id: "hydraphur", name: "Hydraphur", x: -34000, y: 9000, kind: "Fortress world", side: "Imperium", tier: 2,
    note: "Fleet base of the Segmentum Pacificus." },
  { id: "bakka", name: "Bakka", x: -9000, y: 28000, kind: "Fortress world", side: "Imperium", tier: 2,
    note: "Fleet base of the Segmentum Tempestus." },
  { id: "kar-duniash", name: "Kar Duniash", x: 20000, y: 6000, kind: "Fortress world", side: "Imperium", tier: 2,
    note: "Fleet base of the Segmentum Ultima." },
  { id: "fenris", name: "Fenris", x: -29000, y: -14000, kind: "Death world", side: "Imperium", tier: 1,
    note: "An ice-and-fire death world, home of the Space Wolves." },
  { id: "medusa", name: "Medusa", x: -31000, y: -21500, kind: "Death world", side: "Imperium", tier: 2,
    note: "A storm-wracked world of nomad clans, home of the Iron Hands." },
  { id: "vigilus", name: "Vigilus", x: -8000, y: -12600, kind: "Hive world", side: "Imperium", tier: 2,
    note: "Guards the mouth of the Nachmund Gauntlet, one of the few stable passages across the Great Rift." },
  { id: "baal", name: "Baal", x: 22000, y: -14000, kind: "Death world", side: "Imperium", tier: 1,
    note: "A desert world of the Red Scar, home of the Blood Angels. Survived a siege by Hive Fleet Leviathan." },
  { id: "nocturne", name: "Nocturne", x: 25000, y: 21000, kind: "Death world", side: "Imperium", tier: 2,
    note: "A volcanic world with a wandering moon, home of the Salamanders." },
  { id: "macragge", name: "Macragge", x: 33000, y: 7000, kind: "Civilised world", side: "Imperium", tier: 1,
    note: "Capital of Ultramar and home of the Ultramarines. Held against Hive Fleet Behemoth." },
  { id: "calth", name: "Calth", x: 31600, y: 9600, kind: "Civilised world", side: "Imperium", tier: 3,
    note: "A world of Ultramar whose surface was ruined in the Horus Heresy; its people live underground." },
  { id: "iax", name: "Iax", x: 34600, y: 9100, kind: "Agri world", side: "Imperium", tier: 3,
    note: "The garden world of Ultramar." },
  { id: "tau", name: "T'au", x: 41000, y: -2000, kind: "Xenos world", side: "T'au", tier: 1,
    note: "Home world of the T'au Empire on the Eastern Fringe." },
  { id: "dalyth", name: "Dal'yth", x: 39400, y: -300, kind: "Xenos world", side: "T'au", tier: 3,
    note: "One of the oldest septs of the T'au Empire." },
  { id: "ulthwe", name: "Ulthwé", x: -26500, y: -28000, kind: "Craftworld", side: "Aeldari", tier: 2,
    note: "A craftworld that keeps its watch near the Eye of Terror." },
  { id: "iyanden", name: "Iyanden", x: 40000, y: -17000, kind: "Craftworld", side: "Aeldari", tier: 3,
    note: "A craftworld gutted by the Tyranids, now crewed largely by its dead." },
  { id: "sicarus", name: "Sicarus", x: -24000, y: -23000, kind: "Daemon world", side: "Chaos", tier: 3,
    note: "A daemon world inside the Eye of Terror." },
  { id: "medrengard", name: "Medrengard", x: -25600, y: -23100, kind: "Daemon world", side: "Chaos", tier: 3,
    note: "The fortress world of the Iron Warriors, inside the Eye." },
  { id: "planet-sorcerers", name: "Planet of the Sorcerers", x: -23700, y: -25200, kind: "Daemon world", side: "Chaos", tier: 3,
    note: "Where the Thousand Sons dwell, inside the Eye." },

  { id: "eye-of-terror", name: "Eye of Terror", x: -24500, y: -24000, kind: "Warp storm", side: "Chaos", tier: 1, r: 4200,
    note: "The greatest warp storm in the galaxy, where realspace and the warp bleed together. Born from the fall of the Aeldari." },
  { id: "maelstrom", name: "The Maelstrom", x: -7200, y: 1600, kind: "Warp storm", side: "Chaos", tier: 1, r: 1900,
    note: "A vast warp storm close to Terra, haunt of pirates and renegades." },
  { id: "ultramar", name: "Ultramar", x: 33000, y: 8200, kind: "Region", side: "Imperium", tier: 2, r: 3000,
    note: "The realm of five hundred worlds ruled from Macragge." },
  { id: "damocles-gulf", name: "Damocles Gulf", x: 37000, y: 1500, kind: "Region", side: "Contested", tier: 2, r: 1800,
    note: "The frontier between the Imperium and the T'au Empire." },
  { id: "sabbat-worlds", name: "Sabbat Worlds", x: -38000, y: -3000, kind: "Region", side: "Contested", tier: 2, r: 3200,
    note: "A cluster of systems in Segmentum Pacificus, retaken from Chaos in a long crusade." },
  { id: "calixis", name: "Calixis Sector", x: -6000, y: -30000, kind: "Region", side: "Imperium", tier: 2, r: 3000,
    note: "A sector on the northern edge of Imperial space." },
  { id: "koronus", name: "Koronus Expanse", x: -3500, y: -37500, kind: "Region", side: "Unaligned", tier: 2, r: 4200,
    note: "Unexplored space beyond Calixis, reached through a single warp passage and claimed by Rogue Traders." },
  { id: "octarius", name: "Octarius", x: 25000, y: -24000, kind: "Region", side: "Orks", tier: 2, r: 2600,
    note: "An Ork empire locked in war with a Tyranid hive fleet." },
  { id: "ghoul-stars", name: "Ghoul Stars", x: 30000, y: -35000, kind: "Region", side: "Unaligned", tier: 2, r: 5500,
    note: "A dark, little-charted reach at the north-eastern rim." },
  { id: "nachmund", name: "Nachmund Gauntlet", x: -8000, y: -10200, kind: "Region", side: "Contested", tier: 2, r: 1500,
    note: "One of the few stable routes across the Great Rift between Imperium Sanctus and Imperium Nihilus." }
];

/*
  The Great Rift (Cicatrix Maledictum), as points from the Eye of Terror eastward.
*/
window.RIFT = [
  [-24500, -24000], [-19300, -19300], [-14000, -14600], [-8000, -10400], [0, -7200],
  [10000, -5200], [20000, -4600], [30000, -5600], [36500, -7600], [42000, -10500]
];
