import { expect, test } from "bun:test";
import { BoxGeometry, Group, Mesh } from "three";
import { footprint } from "../../web/src/footprint";
import { Navigation, wallIntersection } from "../../web/src/navigation";

test("a rotated base blocks at the mesh and leaves space below its canopy", () => {
  const tree = new Group();
  tree.position.set(5, 2, 6);
  tree.rotation.y = Math.PI / 4;
  const trunk = new Mesh(new BoxGeometry(1, 1, 1));
  trunk.position.y = 0.5;
  const crown = new Mesh(new BoxGeometry(4, 1, 4));
  crown.position.y = 2;
  tree.add(trunk, crown);
  const wall = footprint(tree)!;
  const navigation = new Navigation(16, 16, [wall]);
  expect(navigation.valid({ x: 5, z: 6 })).toBe(false);
  expect(navigation.valid({ x: 5.65, z: 6.65 })).toBe(true);
  expect(navigation.valid({ x: 6.5, z: 6 })).toBe(true);
  const spawn = navigation.spawnPoint({ x: 5, z: 6 });
  expect(navigation.valid(spawn)).toBe(true);
  expect(wallIntersection({ x: 3, z: 6 }, { x: 7, z: 6 }, wall)).toBeCloseTo(
    (2 - Math.SQRT1_2) / 4,
    6,
  );
});
