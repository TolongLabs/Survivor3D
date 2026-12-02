import { expect, test } from "bun:test";
import * as T from "three";
import { MeshKit } from "../../web/src/meshes";
import { PartBatches, PART_LAYER } from "../../web/src/batches";

function instances(scene: T.Scene) {
  const result: T.InstancedMesh[] = [];
  scene.traverse((obj) => {
    if (obj instanceof T.InstancedMesh && obj.visible) result.push(obj);
  });
  return result;
}

test("Parts of the same geometry and different colors render in one instance batch", () => {
  const kit = new MeshKit(),
    batches = new PartBatches(),
    scene = new T.Scene();
  const actor = new T.Group();
  actor.position.set(2, 3, 4);
  scene.add(actor);
  const a = kit.piece(actor, "#abcdef", 0, 1, 2, 0.5, 1, 1);
  const b = kit.piece(actor, "#5511cc", 0, 3, 4, 1, 1, 1);
  batches.update(scene);
  const [batch] = instances(scene);
  expect(batch.count).toBe(2);
  expect(instances(scene)).toHaveLength(1);
  expect(a.layers.isEnabled(PART_LAYER)).toBe(true);
  expect(a.layers.isEnabled(0)).toBe(false);
  const matrix = new T.Matrix4(),
    color = new T.Color();
  batch.getMatrixAt(0, matrix);
  expect(matrix.elements).toEqual(a.matrixWorld.elements);
  batch.getColorAt(1, color);
  expect(color.getHexString()).toBe(
    b.material instanceof T.MeshStandardMaterial
      ? b.material.color.getHexString()
      : "",
  );
  actor.visible = false;
  batches.update(scene);
  expect(instances(scene)).toHaveLength(0);
  actor.visible = true;
  a.visible = false;
  batches.update(scene);
  expect(instances(scene)[0].count).toBe(1);
  batches.dispose();
  expect(instances(scene)).toHaveLength(0);
  kit.dispose();
});

test("Batch growth retains every part, separating emissive and non-shadow casting parts", () => {
  const kit = new MeshKit(),
    batches = new PartBatches(),
    scene = new T.Scene();
  for (let i = 0; i < 65; i++) kit.piece(scene, "#aabbcc", i, 0, 0, 1, 1, 1);
  kit.piece(scene, "#ffffff", 0, 1, 0, 1, 1, 1, "box", true);
  const noShadow = kit.piece(scene, "#aabbcc", 0, 1, 0, 1, 1, 1);
  noShadow.castShadow = false;
  batches.update(scene);
  expect(
    instances(scene)
      .map((b) => b.count)
      .sort((a, b) => a - b),
  ).toEqual([1, 1, 65]);
  batches.dispose();
  kit.dispose();
});
