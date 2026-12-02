/** Raised silhouettes placed over the landmarks in the original painted maps.
 * Coordinates are centers in 64px tile units (x east, z south).
 * These are visual overlays; the TMX collision layer remains authoritative.
 */
export type SceneryKind =
  | "rune"
  | "runeTeal"
  | "bush"
  | "goldShrine"
  | "tree"
  | "palm"
  | "rock"
  | "statue"
  | "pillar"
  | "ruin"
  | "crate"
  | "barrel"
  | "growth"
  | "thorn"
  | "lamp"
  | "tomb"
  | "ice"
  | "bunker"
  | "reactor"
  | "console";

export type Scenery = {
  kind: SceneryKind;
  x: number;
  z: number;
  scale: number;
};

const at = (kind: SceneryKind, x: number, z: number, scale = 1): Scenery => ({
  kind,
  x,
  z,
  scale,
});

export const scenery: Record<string, Scenery[]> = {
  stranded_island: [
    // Jungle clearings, gold idols, broken standing stones and beach palms.
    at("tree", 17.44, 15.17, 1.4),
    at("tree", 21.11, 21.38, 1.3),
    at("tree", 23.2, 23.68, 1.3),
    at("tree", 21.06, 25.64, 1.3),
    at("tree", 29.38, 20.97, 1.3),
    at("tree", 34.2, 25.47, 1.4),
    at("tree", 30.98, 27.28, 1.4),
    at("tree", 11.0, 28.25, 1.4),
    at("tree", 8.65, 32.81, 1.5),
    at("tree", 3.12, 15.29, 1.6),
    at("tree", 13.37, 8.84, 0.9),
    at("tree", 33.03, 6.7, 1.6),
    at("tree", 37.23, 13.56, 1.5),
    at("tree", 43.85, 19.62, 1.3),
    at("rock", 18.7, 23.5),
    at("rock", 26.2, 21.6, 0.7),
    at("rune", 23.46, 27.55, 1.1),
    at("goldShrine", 33.5, 22.6, 1.35),
    at("goldShrine", 12.5, 31.6, 1.35),
    at("pillar", 28.4, 18.8, 0.7),
    at("pillar", 32.4, 12.8, 0.9),
    at("pillar", 38.8, 30, 1.2),
    at("pillar", 36.4, 35.2, 0.9),
    at("crate", 36.7, 36.2, 0.8),
    at("barrel", 35.7, 36.2, 0.7),
    at("palm", 24.95, 36.11, 1.4),
    at("palm", 30.03, 35.27, 1.3),
    at("palm", 42.32, 25.44, 1.2),
    at("palm", 12.44, 38.16, 1.2),
    at("palm", 6.86, 37.98, 1.2),
    at("palm", 35.26, 41.03, 1.2),
    at("palm", 43.06, 40.99, 1.2),
    at("palm", 27.23, 43.36, 1.3),
  ],
  overgrown_hamlet: [
    // Temple terrace and statue near the initial staircase.
    at("pillar", 12.4, 6.6, 1.1),
    at("pillar", 17.5, 6.7, 1.1),
    at("runeTeal", 17.55, 10.55, 0.85),
    at("bush", 12.3, 9.8, 1),
    at("statue", 12.4, 13.5, 1.1),
    at("crate", 17, 14.2, 0.85),
    at("rock", 20.9, 12.1, 0.7),
    at("pillar", 10.1, 17.6, 0.9),
    at("tree", 25.5, 15.6, 1.7),
    at("rock", 22, 17.7, 0.7),
    at("pillar", 15, 21.3, 1.25),
    at("barrel", 21.4, 21.4),
    at("pillar", 29, 19.9, 1.1),
    at("pillar", 38, 10.2, 1.4),
    at("pillar", 41, 14.6, 1.1),
    at("barrel", 36.1, 16, 0.8),
    at("crate", 38.9, 23.2, 1.15),
    at("ruin", 36, 21.8, 1.8),
    at("statue", 35.6, 27.4, 1.1),
    at("pillar", 23.6, 28, 1.3),
    at("pillar", 29, 28, 1.2),
    at("ruin", 18.5, 28.7, 1.1),
    at("crate", 25.7, 26.5, 0.8),
    at("tomb", 18.6, 33.6, 1.5),
    at("tomb", 24.7, 33.6, 1.5),
    at("crate", 7.2, 29.5, 0.8),
    at("barrel", 8.2, 30.8, 0.85),
    at("tree", 40, 30.9, 1.7),
    at("tree", 22, 39, 1.9),
    ...[19.5, 22, 24.7, 27].map((z) => at("tomb", 42.2, z, 0.85)),
  ],
  cursed_wasteland: [
    // Organic growths and jagged outcrops around the ravines.
    at("growth", 14.5, 7.2, 2.3),
    at("growth", 13.1, 1.4, 1.2),
    at("growth", 12.7, 10.8, 0.9),
    at("thorn", 13, 12.5, 1.6),
    at("thorn", 13, 18.8, 1.6),
    at("thorn", 20.1, 9.1, 2.1),
    at("growth", 17, 19, 0.95),
    at("growth", 16, 28.5, 1.2),
    at("rock", 27.8, 17, 1.1),
    at("rock", 37.5, 14.3, 1.6),
    at("growth", 38.1, 3.4, 1.2),
    at("thorn", 48, 17.1, 2.6),
    at("rock", 37.8, 24, 1.6),
    at("thorn", 23.5, 28, 1.5),
    at("thorn", 29, 35, 2),
    at("thorn", 34.5, 41.8, 2),
    at("rock", 29.6, 35.7, 1.4),
    at("growth", 3, 35.6, 2.5),
    at("growth", 18.3, 41.9, 1.1),
    at("rock", 12.6, 30.9, 1.2),
    at("growth", 47, 31, 1.4),
    at("growth", 42.2, 48.7, 1.8),
  ],
  sunken_canals: [
    // Canal embankments, tombs, lanterns and remnants of the drowned city.
    at("tree", 23.4, 14.6, 1.6),
    at("lamp", 19.4, 9.5, 1.1),
    at("lamp", 27.7, 9.5, 1.1),
    at("lamp", 23.3, 36.9, 1.45),
    at("tomb", 23.4, 39.1, 1.1),
    at("lamp", 10, 5.4, 0.8),
    at("lamp", 18.1, 1.1, 0.8),
    at("lamp", 31.2, 1.6, 0.85),
    at("lamp", 47, 2.1, 0.75),
    at("barrel", 4.3, 8.4, 0.95),
    at("crate", 38.6, 9.1, 1.4),
    at("barrel", 37.1, 9.7, 0.9),
    at("tomb", 23.4, 1.5, 1.4),
    at("tomb", 8.6, 18.8, 1.1),
    at("thorn", 34.5, 25.7, 1.3),
    at("rock", 36, 16.8, 1.2),
    at("tree", 48.8, 24, 1.9),
    at("tree", 48.8, 31, 2.1),
    at("crate", 3.5, 32.1, 0.9),
    at("growth", 19.3, 43, 1.1),
    at("growth", 26.5, 41.1, 1.1),
    at("statue", 35.1, 45.4, 0.95),
    ...[44, 47.7].flatMap((z) =>
      [45.5, 48.3].map((x) => at("tomb", x, z, 0.85)),
    ),
  ],
  icy_vaults: [
    // Vault roofs and facades use source UV geometry; do not add a duplicate box over them.
    at("ice", 26.8, 8.2, 2.0),
    at("ice", 17.9, 1.9, 0.85),
    at("ice", 32.7, 0.8, 0.75),
    at("ice", 44.4, 12.2, 1.5),
    at("ice", 46.5, 18.1, 1.5),
    at("ice", 47, 27, 1.8),
    at("ice", 39.1, 23.1, 2.1),
    at("ice", 40, 38.6, 2.3),
    at("ice", 47.1, 34.1, 2.2),
    at("ice", 7.3, 32, 2.6),
    at("ice", 5.6, 38.3, 2.3),
    at("ice", 8.3, 44.5, 2.1),
    at("ice", 18.4, 45.3, 2.2),
    at("reactor", 14, 3, 1.5),
    at("reactor", 32.4, 30.2, 2.1),
    at("crate", 40.8, 13.7, 0.75),
    at("crate", 43.7, 31.9, 0.9),
    at("crate", 36.4, 28.5, 0.65),
    at("crate", 17, 41.6, 0.65),
  ],
  celestite_facility: [
    // Two giant cyan energy wells, energy-conduit consoles and test vessels.
    at("reactor", 23.6, 15.2, 4),
    at("reactor", 23.7, 38, 3.3),
    at("console", 27.8, 27.5, 1.6),
    at("console", 17.8, 26, 1.7),
    at("console", 18.3, 29.2, 1.3),
    at("console", 33.7, 19.2, 1.4),
    at("console", 13.8, 15.6, 1.15),
    at("console", 5.7, 19.6, 1.2),
    at("console", 7, 26.7, 1.3),
    at("console", 12.1, 32.6, 1.4),
    at("console", 14.3, 39.3, 1.2),
    at("console", 35, 33.7, 1.2),
    at("console", 37.3, 30.4, 1.0),
    at("console", 33.1, 23.9, 1.4),
    at("console", 45, 23, 1.6),
    at("console", 14, 3.9, 1.5),
    at("console", 41.4, 4.3, 1.3),
    at("pillar", 6.1, 5.1, 1.5),
    at("pillar", 29, 4.4, 1.2),
    at("pillar", 46.3, 14.7, 1.2),
    at("pillar", 49, 40, 1.2),
  ],
};
