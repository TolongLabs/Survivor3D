import * as T from "three";

/** Reserved source layer: original transforms remain in the scene graph but only batches render. */
export const PART_LAYER = 1;

interface Batch {
  mesh: T.InstancedMesh;
  capacity: number;
  parts: T.Mesh<T.BufferGeometry, T.MeshStandardMaterial>[];
}

/** Draw identical low-poly primitives together, preserving color, transform and visibility. */
export class PartBatches {
  private readonly material = new T.MeshStandardMaterial({
    color: 0xffffff,
    roughness: 0.92,
    flatShading: true,
  });
  private readonly batches = new Map<string, Batch>();
  private readonly root = new T.Group();

  update(scene: T.Scene) {
    if (!this.root.parent) scene.add(this.root);
    scene.updateMatrixWorld(true);
    for (const batch of this.batches.values()) batch.parts.length = 0;
    scene.traverseVisible((object) => {
      if (!(object instanceof T.Mesh) || !object.layers.isEnabled(PART_LAYER))
        return;
      const part = object as T.Mesh<T.BufferGeometry, T.MeshStandardMaterial>;
      // Emissive parts retain their authored material; all other colors are per-instance.
      const glowing = part.material.emissiveIntensity > 0;
      const key = `${part.geometry.uuid}:${glowing ? part.material.uuid : "color"}:${part.castShadow}:${part.receiveShadow}`;
      let batch = this.batches.get(key);
      if (!batch) {
        const mesh = this.create(part, glowing, 32);
        batch = { mesh, capacity: 32, parts: [] };
        this.batches.set(key, batch);
      }
      batch.parts.push(part);
    });
    for (const batch of this.batches.values()) {
      let { mesh } = batch;
      if (batch.parts.length > batch.capacity) {
        const part = batch.parts[0]!;
        this.root.remove(mesh);
        mesh.dispose();
        batch.capacity = 2 ** Math.ceil(Math.log2(batch.parts.length));
        mesh = batch.mesh = this.create(
          part,
          part.material.emissiveIntensity > 0,
          batch.capacity,
        );
      }
      mesh.count = batch.parts.length;
      mesh.visible = mesh.count > 0;
      for (let i = 0; i < mesh.count; i++) {
        const part = batch.parts[i]!;
        mesh.setMatrixAt(i, part.matrixWorld);
        if (mesh.material === this.material)
          mesh.setColorAt(i, part.material.color);
      }
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    }
  }

  private create(
    part: T.Mesh<T.BufferGeometry, T.MeshStandardMaterial>,
    glowing: boolean,
    capacity: number,
  ) {
    const mesh = new T.InstancedMesh(
      part.geometry,
      glowing ? part.material : this.material,
      capacity,
    );
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
    if (!glowing) {
      // Allocate color before first render so shader compilation sees instanceColor.
      mesh.setColorAt(0, part.material.color);
      mesh.instanceColor!.setUsage(T.DynamicDrawUsage);
    }
    mesh.castShadow = part.castShadow;
    mesh.receiveShadow = part.receiveShadow;
    mesh.frustumCulled = false;
    mesh.count = 0;
    this.root.add(mesh);
    return mesh;
  }

  dispose() {
    for (const batch of this.batches.values()) batch.mesh.dispose();
    this.root.clear();
    this.root.removeFromParent();
    this.batches.clear();
    this.material.dispose();
  }
}
