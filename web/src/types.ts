export interface Point {
  x: number;
  z: number;
}
export interface Wall extends Point {
  edges?: { nx: number; nz: number; offset: number }[];
  w: number;
  d: number;
}
export interface Level {
  slug: string;
  name: string;
  width: number;
  depth: number;
  ground: string;
  music: string;
  dialogue: string[];
  player: Point;
  spawns: Point[];
  walls: Wall[];
  limits: Record<string, number>;
}
export interface Campaign {
  levels: Level[];
  ending: string[];
}
