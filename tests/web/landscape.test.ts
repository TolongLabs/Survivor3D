import { expect, test } from "bun:test";
import { Vector3 } from "three";
import campaign from "../../web/generated/campaign.json";
import { Landscape, horizon } from "../../web/src/landscape";

for (const level of campaign.levels)
  test(level.name + " gameplay height matches the rendered triangles", () => {
    const land = new Landscape(level);
    const pos = land.geometry.getAttribute("position"),
      indices = land.geometry.getIndex()!;
    const a = new Vector3(),
      b = new Vector3(),
      c = new Vector3();
    let lowest = Infinity,
      highest = -Infinity;
    for (let i = 0; i < indices.count; i += 3) {
      a.fromBufferAttribute(pos, indices.getX(i));
      b.fromBufferAttribute(pos, indices.getX(i + 1));
      c.fromBufferAttribute(pos, indices.getX(i + 2));
      if (a.x < 0 || a.z < 0 || a.x >= level.width || a.z >= level.depth)
        continue;
      const center = new Vector3()
        .addVectors(a, b)
        .add(c)
        .multiplyScalar(1 / 3);
      expect(Math.abs(land.height(center.x, center.z) - center.y)).toBeLessThan(
        0.00001,
      );
      lowest = Math.min(lowest, center.y);
      highest = Math.max(highest, center.y);
    }
    expect(highest - lowest).toBeGreaterThan(1.9);
    const beyond = horizon(land);
    beyond.computeBoundingBox();
    expect(beyond.boundingBox!.min.x).toBeLessThan(-10);
    expect(beyond.boundingBox!.max.z).toBeGreaterThan(level.depth + 10);
    beyond.dispose();
    land.geometry.dispose();
  });
