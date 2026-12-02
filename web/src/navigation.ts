/** Tile-space coordinates, including a conservative radius for actor clearance. */
import type { Point, Wall } from "./types";
export const ACTOR_RADIUS = 0.18;
const CELL = 0.5;

/** Time of first intersection of a segment with a padded axis-aligned rectangle. */
export function wallIntersection(
  a: Point,
  b: Point,
  wall: Wall,
  padding = 0,
): number {
  let lo = 0,
    hi = 1;
  for (const axis of ["x", "z"] as const) {
    const min = wall[axis] - padding;
    const max = wall[axis] + (axis === "x" ? wall.w : wall.d) + padding;
    const delta = b[axis] - a[axis];
    if (Math.abs(delta) < 1e-8) {
      if (a[axis] <= min || a[axis] >= max) return Infinity;
      continue;
    }
    let near = (min - a[axis]) / delta,
      far = (max - a[axis]) / delta;
    if (near > far) [near, far] = [far, near];
    lo = Math.max(lo, near);
    hi = Math.min(hi, far);
    if (lo >= hi) return Infinity;
  }
  for (const edge of wall.edges ?? []) {
    const start = edge.nx * a.x + edge.nz * a.z - edge.offset - padding;
    const speed = edge.nx * (b.x - a.x) + edge.nz * (b.z - a.z);
    if (Math.abs(speed) < 1e-9) {
      if (start >= 0) return Infinity;
      continue;
    }
    if (speed < 0) lo = Math.max(lo, -start / speed);
    else hi = Math.min(hi, -start / speed);
    if (lo >= hi) return Infinity;
  }
  return lo;
}

export class Navigation {
  private readonly cols: number;
  private readonly rows: number;
  private readonly free: Uint8Array;
  private readonly distance: Int32Array;
  private readonly queue: Int32Array;
  private readonly edges: Uint8Array;
  private target = -1;
  constructor(
    readonly width: number,
    readonly height: number,
    readonly walls: readonly Wall[],
  ) {
    this.cols = Math.ceil(width / CELL);
    this.rows = Math.ceil(height / CELL);
    const size = this.cols * this.rows;
    this.free = new Uint8Array(size);
    this.distance = new Int32Array(size);
    this.queue = new Int32Array(size);
    this.distance.fill(-1);
    this.edges = new Uint8Array(size);
    for (let i = 0; i < size; i++) this.free[i] = +this.valid(this.point(i));
    for (let i = 0; i < size; i++) {
      if (!this.free[i]) continue;
      const col = i % this.cols;
      for (const [k, j] of [
        i - this.cols,
        i + this.cols,
        col > 0 ? i - 1 : -1,
        col < this.cols - 1 ? i + 1 : -1,
      ].entries()) {
        if (
          this.free[j] &&
          this.clear(this.point(i), this.point(j), ACTOR_RADIUS)
        )
          this.edges[i] |= 1 << k;
      }
    }
  }
  valid(p: Point, radius = ACTOR_RADIUS) {
    return (
      p.x >= radius &&
      p.z >= radius &&
      p.x <= this.width - radius &&
      p.z <= this.height - radius &&
      !this.walls.some(
        (w) =>
          p.x > w.x - radius &&
          p.x < w.x + w.w + radius &&
          p.z > w.z - radius &&
          p.z < w.z + w.d + radius &&
          (!w.edges ||
            w.edges.every((e) => e.nx * p.x + e.nz * p.z < e.offset + radius)),
      )
    );
  }
  clear(a: Point, b: Point, radius = 0) {
    return (
      this.valid(b, radius) &&
      !this.walls.some((w) => wallIntersection(a, b, w, radius) !== Infinity)
    );
  }
  move(
    p: Point,
    dx: number,
    dz: number,
    radius = ACTOR_RADIUS,
    canEnter?: (next: Point) => boolean,
  ) {
    const x = { x: p.x + dx, z: p.z };
    if (dx && this.clear(p, x, radius) && (!canEnter || canEnter(x))) p.x = x.x;
    const z = { x: p.x, z: p.z + dz };
    if (dz && this.clear(p, z, radius) && (!canEnter || canEnter(z))) p.z = z.z;
  }
  spawnPoint(p: Point): Point {
    if (this.valid(p)) return { ...p };
    let best: Point | undefined,
      nearest = Infinity;
    for (let i = 0; i < this.free.length; i++) {
      if (!this.free[i]) continue;
      const q = this.point(i),
        d = Math.hypot(q.x - p.x, q.z - p.z);
      if (d < nearest) {
        nearest = d;
        best = q;
      }
    }
    if (!best) throw new Error("Map has no accessible spawn");
    return best;
  }
  private index(p: Point) {
    const x = Math.floor(p.x / CELL),
      z = Math.floor(p.z / CELL);
    return x < 0 || z < 0 || x >= this.cols || z >= this.rows
      ? -1
      : z * this.cols + x;
  }
  private point(i: number): Point {
    return {
      x: ((i % this.cols) + 0.5) * CELL,
      z: (Math.floor(i / this.cols) + 0.5) * CELL,
    };
  }
  /** Nearby clear grid sample; avoid assigning an actor to the other side of a wall. */
  private nearest(p: Point, reachable = false): number {
    const index = this.index(p);
    const good = (i: number) =>
      i >= 0 &&
      this.free[i] &&
      (!reachable || this.distance[i] >= 0) &&
      this.clear(p, this.point(i), ACTOR_RADIUS);
    if (good(index)) return index;
    let best = -1,
      bestDistance = Infinity;
    const col = Math.floor(p.x / CELL),
      row = Math.floor(p.z / CELL);
    for (
      let z = Math.max(0, row - 3);
      z <= Math.min(this.rows - 1, row + 3);
      z++
    ) {
      for (
        let x = Math.max(0, col - 3);
        x <= Math.min(this.cols - 1, col + 3);
        x++
      ) {
        const i = z * this.cols + x;
        const q = this.point(i),
          d = Math.hypot(p.x - q.x, p.z - q.z);
        if (d < bestDistance && good(i)) {
          bestDistance = d;
          best = i;
        }
      }
    }
    return best;
  }
  /** One breadth-first flow field serves every enemy, rebuilt only when the player's cell changes. */
  update(p: Point) {
    const dest = this.nearest(p);
    if (dest === this.target) return;
    this.target = dest;
    this.distance.fill(-1);
    if (dest < 0) return;
    let read = 0,
      write = 1;
    this.queue[0] = dest;
    this.distance[dest] = 0;
    while (read < write) {
      const i = this.queue[read++]!,
        col = i % this.cols;
      const adjacent = [
        i - this.cols,
        i + this.cols,
        col > 0 ? i - 1 : -1,
        col < this.cols - 1 ? i + 1 : -1,
      ];
      for (const [k, j] of adjacent.entries()) {
        if (!(this.edges[i] & (1 << k)) || this.distance[j] >= 0) continue;
        this.distance[j] = this.distance[i] + 1;
        this.queue[write++] = j;
      }
    }
  }
  route(p: Point, target: Point): Point | null {
    if (this.clear(p, target, ACTOR_RADIUS)) return target;
    const current = this.nearest(p, true);
    if (current < 0) return null;
    const col = current % this.cols;
    let next = current;
    for (const i of [
      current - this.cols,
      current + this.cols,
      col > 0 ? current - 1 : -1,
      col < this.cols - 1 ? current + 1 : -1,
    ]) {
      if (
        i < 0 ||
        i >= this.free.length ||
        this.distance[i] < 0 ||
        this.distance[i] >= this.distance[next]
      )
        continue;
      if (this.clear(p, this.point(i), ACTOR_RADIUS)) next = i;
    }
    return this.point(next);
  }
  /** Spawn positions and relocation must be inside the current player's connected region. */
  reachablePoint(p: Point, near?: Point): Point | null {
    if (this.valid(p) && this.nearest(p, true) >= 0) return { ...p };
    let best = -1,
      bestDistance = Infinity;
    for (let i = 0; i < this.free.length; i++) {
      if (this.distance[i] < 0) continue;
      const q = this.point(i);
      const dist = Math.hypot(q.x - p.x, q.z - p.z);
      if (near && Math.hypot(q.x - near.x, q.z - near.z) < 3) continue;
      if (dist < bestDistance) {
        bestDistance = dist;
        best = i;
      }
    }
    if (best < 0 && near) return this.reachablePoint(p);
    return best < 0 ? null : this.point(best);
  }
}
