import { Mesh, Object3D, Box3, Vector3 } from "three";
import type { Point, Wall } from "./types";

const turn = (a: Point, b: Point, c: Point) =>
  (b.x - a.x) * (c.z - a.z) - (b.z - a.z) * (c.x - a.x);
/** Horizontal hull of the solid base. Crown, roof and decorative overhangs
 * above the base do not expand the walk blocker. */
export function footprint(group: Object3D): Wall | undefined {
  group.updateWorldMatrix(true, true);
  const points: Point[] = [],
    v = new Vector3(),
    box = new Box3();
  const parts: Mesh[] = [];
  group.traverse((o) => {
    if (o instanceof Mesh) parts.push(o);
  });
  const floor = group.position.y;
  for (const mesh of parts) {
    const geo = mesh.geometry;
    if (!geo.boundingBox) geo.computeBoundingBox();
    box.copy(geo.boundingBox!).applyMatrix4(mesh.matrixWorld);
    if (box.min.y > floor + 0.28 * group.scale.y || box.max.y < floor - 0.02)
      continue;
    const pos = geo.getAttribute("position");
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
      points.push({ x: v.x, z: v.z });
    }
  }
  if (points.length < 3) return;
  points.sort((a, b) => a.x - b.x || a.z - b.z);
  function chain(vertices: Point[]) {
    const side: Point[] = [];
    for (const p of vertices) {
      while (
        side.length >= 2 &&
        turn(side[side.length - 2], side[side.length - 1], p) <= 1e-7
      )
        side.pop();
      side.push(p);
    }
    side.pop();
    return side;
  }
  const hull = [...chain(points), ...chain(points.reverse())];
  if (hull.length < 3) return;
  const xs = hull.map((p) => p.x),
    zs = hull.map((p) => p.z),
    x = Math.min(...xs),
    z = Math.min(...zs);
  return {
    x,
    z,
    w: Math.max(...xs) - x,
    d: Math.max(...zs) - z,
    edges: hull.map((p, i) => {
      const q = hull[(i + 1) % hull.length],
        len = Math.hypot(q.x - p.x, q.z - p.z),
        nx = (q.z - p.z) / len,
        nz = (p.x - q.x) / len;
      return { nx, nz, offset: nx * p.x + nz * p.z };
    }),
  };
}
