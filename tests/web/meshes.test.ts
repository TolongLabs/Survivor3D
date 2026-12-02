import { expect, test } from "bun:test";
import { Box3, Vector3 } from "three";
import {
  MeshKit,
  makeActor,
  makeScenery,
  equip,
  poseActor,
} from "../../web/src/meshes";
import { scenery } from "../../web/src/scenery";
import { ENEMY_STATS } from "../../web/src/simulation";

test("Every original enemy and the player have finite, raised 3D geometry", () => {
  const kit = new MeshKit();
  for (const kind of ["player", ...Object.keys(ENEMY_STATS)]) {
    const rig = makeActor(kit, kind, 5, 9);
    const bounds = new Box3().setFromObject(rig.root);
    expect(bounds.max.y).toBeGreaterThan(0.65);
    expect(
      bounds.getCenter(new Vector3()).distanceTo(new Vector3(5, 0, 9)),
    ).toBeLessThan(2);
    expect(rig.root.children.length).toBeGreaterThan(0);
  }
  kit.dispose();
});

test("Run, strafe, recoil and hit poses update the rig; reduced motion drops bob", () => {
  const kit = new MeshKit(),
    rig = makeActor(kit, "player", 0, 0);
  poseActor(rig, 0, -0.1, 0, 0, 0.016, false);
  expect(rig.legs[0].rotation.x).not.toBe(0);
  rig.recoil = 1;
  poseActor(rig, 0.1, -0.1, 0, 0.2, 0.016, true);
  expect(rig.legs[0].rotation.z).not.toBe(0);
  expect(rig.body.position.y).toBe(0);
  expect(rig.gun.rotation.x).toBeLessThan(0);
  expect(rig.flash.visible).toBe(true);
  poseActor(rig, 0.1, -0.1, Math.PI / 2, 0, 0.016, true);
  expect(rig.root.rotation.y).toBe(-Math.PI / 2);
  expect(rig.flash.visible).toBe(false);
  kit.dispose();
});

test("All seven weapons have a non-empty 3D model", () => {
  const kit = new MeshKit(),
    rig = makeActor(kit, "player", 0, 0);
  const profiles = new Set<string>();
  for (let i = 1; i <= 7; i++) {
    equip(kit, rig, i);
    expect(rig.weapon).toBe(i);
    expect(rig.gun.children.length).toBeGreaterThanOrEqual(3);
    profiles.add(
      JSON.stringify(
        rig.gun.children.map((part) => [
          part.position.toArray(),
          part.scale.toArray(),
          part.rotation.toArray(),
        ]),
      ),
    );
  }
  expect(profiles.size).toBe(7);
  kit.dispose();
});

test("Raised landmarks for all six maps stay above the ground plane", () => {
  const kit = new MeshKit();
  expect(Object.keys(scenery)).toHaveLength(6);
  for (const props of Object.values(scenery))
    for (const prop of props) {
      const group = makeScenery(kit, prop.kind, prop.x, prop.z, prop.scale);
      const bounds = new Box3().setFromObject(group);
      expect(bounds.max.y).toBeGreaterThan(0);
      expect(Number.isFinite(bounds.max.y)).toBe(true);
    }
  kit.dispose();
});
