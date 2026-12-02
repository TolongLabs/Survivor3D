import * as T from "three";
import {
  Landscape,
  horizon,
  groundPigment,
  surfaceTexture,
  skyDome,
} from "./landscape";
import { footprint } from "./footprint";
import { PART_LAYER, PartBatches } from "./batches";
import type { Level, Wall } from "./types";
import type { Simulation, Effect } from "./simulation";
import { WEAPONS } from "./simulation";
import {
  MeshKit,
  makeActor,
  makeScenery,
  equip,
  poseActor,
  type ActorRig,
} from "./meshes";
import { scenery } from "./scenery";

const palette: Record<string, [string, string, string, string]> = {
  stranded_island: ["#84afbf", "#ffdeb1", "#9c8457", "#c5a56b"],
  overgrown_hamlet: ["#818e6c", "#e2e8b8", "#77776b", "#a8a28d"],
  cursed_wasteland: ["#b38376", "#ffc2a0", "#784943", "#b88069"],
  sunken_canals: ["#3e595b", "#eae2ab", "#575d55", "#888d7a"],
  icy_vaults: ["#a7c3d7", "#e2f5ff", "#67849f", "#d5e8f1"],
  celestite_facility: ["#282b45", "#9eb5f2", "#394451", "#60657c"],
};

interface Occluder {
  group: T.Object3D;
  bounds: T.Box3;
}
interface EffectMesh {
  group: T.Group;
  corpse?: ActorRig;
}

/** Tile-space projection shared by aim, follow camera and moving actors. */
export class World {
  private renderer: T.WebGLRenderer;
  private scene = new T.Scene();
  private camera = new T.PerspectiveCamera(60, 1, 0.08, 95);
  private raycaster = new T.Raycaster();
  private landscape?: Landscape;
  readonly solids: Wall[] = [];
  private groundMaterial?: T.MeshStandardMaterial;
  private aimPoint = new T.Vector3();
  private cameraReady = false;
  private cameraTarget = new T.Vector3();
  private desiredCamera = new T.Vector3();
  private desiredTarget = new T.Vector3();
  private viewRay = new T.Ray();
  private rayHit = new T.Vector3();
  private lookAt = new T.Vector3();
  private occluders: Occluder[] = [];
  private kit = new MeshKit();
  private batches = new PartBatches();
  private groundTexture?: T.Texture;
  private ground?: T.Mesh<T.BufferGeometry, T.MeshStandardMaterial>;
  private sky?: ReturnType<typeof skyDome>;
  private sun?: T.DirectionalLight;
  private fill?: T.PointLight;
  private terrainGeometries: T.BufferGeometry[] = [];
  private terrainMaterials: T.Material[] = [];
  private player?: ActorRig;
  private enemies = new Map<number, ActorRig>();
  private shots = new Map<number, T.Mesh>();
  private effects = new Map<number, EffectMesh>();
  private width = 0;
  private height = 0;
  private generation = 0;
  private previousHit = 0;
  private shake = 0;
  private death = 0;
  private time = 0;
  private disposed = false;

  constructor(private canvas: HTMLCanvasElement) {
    this.renderer = new T.WebGLRenderer({
      canvas,
      antialias: false,
      alpha: false,
      powerPreference: "high-performance",
    });
    this.renderer.setPixelRatio(1);
    this.renderer.outputColorSpace = T.SRGBColorSpace;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = T.PCFShadowMap;
    this.canvas.style.imageRendering = "pixelated";
  }

  private clear() {
    this.batches.dispose();
    this.batches = new PartBatches();
    this.scene.clear();
    this.kit.dispose();
    this.kit = new MeshKit();
    this.ground?.geometry.dispose();
    this.ground?.material.map?.dispose();
    this.ground?.material.dispose();
    this.groundTexture?.dispose();
    this.groundMaterial?.dispose();
    this.landscape = undefined;
    this.sun?.shadow.dispose();
    this.terrainGeometries.forEach((g) => g.dispose());
    this.terrainGeometries = [];
    this.terrainMaterials.forEach((m) => m.dispose());
    this.terrainMaterials = [];
    this.ground = undefined;
    this.groundTexture = undefined;
    this.sky = undefined;
    this.sun = undefined;
    this.fill = undefined;
    this.player = undefined;
    this.enemies.clear();
    this.shots.clear();
    this.effects.clear();
    this.occluders = [];
    this.solids.length = 0;
    this.cameraReady = false;
    this.previousHit = 0;
    this.shake = 0;
    this.death = 0;
    this.time = 0;
  }

  async load(level: Level): Promise<void> {
    if (this.disposed) return;
    const generation = ++this.generation;
    this.clear();
    const texture = await new T.TextureLoader().loadAsync(
      `${import.meta.env.BASE_URL}${level.ground}`,
    );
    if (this.disposed || generation !== this.generation) {
      texture.dispose();
      return;
    }
    this.groundTexture = texture;
    texture.colorSpace = T.SRGBColorSpace;
    texture.magFilter = T.NearestFilter;
    texture.minFilter = T.NearestMipmapNearestFilter;
    const [sky, light, wall, cap] =
      palette[level.slug] ?? palette.stranded_island!;
    this.scene.background = new T.Color(sky);
    this.sky = skyDome(sky, light);
    this.terrainMaterials.push(this.sky.material);
    this.terrainGeometries.push(this.sky.geometry);
    this.scene.add(this.sky);
    this.scene.fog = new T.Fog(sky, 21, 69);
    this.scene.add(new T.HemisphereLight(light, "#62566a", 2.0));
    const sun = (this.sun = new T.DirectionalLight(light, 1.65));
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    sun.shadow.bias = -0.00065;
    sun.shadow.camera.left = -10;
    sun.shadow.camera.right = 10;
    sun.shadow.camera.top = 10;
    sun.shadow.camera.bottom = -10;
    sun.shadow.camera.near = 0.5;
    sun.shadow.camera.far = 34;
    this.scene.add(sun, sun.target);
    if (level.slug === "celestite_facility") {
      this.fill = new T.PointLight("#dfdeec", 6, 5, 1.3);
      this.scene.add(this.fill);
    }
    const land = (this.landscape = new Landscape(
      level,
      groundPigment(texture.image, level),
    ));
    this.groundMaterial = new T.MeshStandardMaterial({
      map: texture,
      roughness: 1,
    });
    const ground = (this.ground = new T.Mesh(
      land.geometry,
      new T.MeshStandardMaterial({
        vertexColors: true,
        map: surfaceTexture(level.slug),
        flatShading: true,
        roughness: 1,
      }),
    ));
    ground.receiveShadow = true;
    this.scene.add(ground);
    const skyline = horizon(land);
    const skylineMaterial = new T.MeshStandardMaterial({
      vertexColors: true,
      flatShading: true,
      roughness: 1,
    });
    this.terrainMaterials.push(skylineMaterial);
    this.scene.add(new T.Mesh(skyline, skylineMaterial));
    this.terrainGeometries.push(skyline);
    const terrainSide = new T.MeshStandardMaterial({
      color: wall,
      vertexColors: true,
      flatShading: true,
      roughness: 1,
    });
    const naturalCap = new T.MeshStandardMaterial({
      color: level.slug === "icy_vaults" ? "#c2dae4" : "#b87959",
      roughness: 1,
      flatShading: true,
    });
    this.terrainMaterials.push(terrainSide, naturalCap);
    // Sample the actual painted mask rather than treating dark-blue ravine collision
    // rectangles like raised red cliff faces. This only affects visual geometry.
    const ravine =
      level.slug === "cursed_wasteland"
        ? this.ravineMask(texture, level)
        : null;
    const architecture =
      level.slug === "overgrown_hamlet" || level.slug === "celestite_facility";
    // Walls are grounded in the source collision rectangles. Do not extrude
    // ocean, canal water or oversized invisible boundary collision rectangles.
    for (const w of level.walls) {
      const min = Math.min(w.w, w.d),
        max = Math.max(w.w, w.d);
      if (max < 1.2 || max > 13 || min < 0.12) continue;
      if (level.slug === "stranded_island" && min > 0.6) continue;
      if (ravine?.(w)) continue;
      // Wasteland collision stair-steps trace a continuous ridge. Their relief
      // is already part of the heightfield; only broad outcrops need a cap.
      if (level.slug === "cursed_wasteland" && min < 2) continue;
      // The two celestite energy wells already have raised bespoke meshes.
      if (
        level.slug === "celestite_facility" &&
        (scenery[level.slug] ?? []).some(
          (p) =>
            p.kind === "reactor" &&
            Math.abs(p.x - (w.x + w.w / 2)) < 3.8 &&
            Math.abs(p.z - (w.z + w.d / 2)) < 4.8,
        )
      )
        continue;
      // Not every collider is a wall: highlighted source props already have a mesh.
      if (
        max < 3.3 &&
        (scenery[level.slug] ?? []).some(
          (p) =>
            p.x > w.x - 0.25 &&
            p.x < w.x + w.w + 0.25 &&
            p.z > w.z - 0.25 &&
            p.z < w.z + w.d + 0.25,
        )
      )
        continue;
      const terrain =
        level.slug === "icy_vaults" || level.slug === "cursed_wasteland";
      if (level.slug === "sunken_canals" && min > 0.75) continue;
      if (!terrain && min > 2.7) continue;
      if (terrain && min > 6.5) continue;
      if (min > 1.2 && max < 2.5) continue;
      const h = terrain
        ? Math.min(1.7, 0.28 + min * 0.31)
        : level.slug === "celestite_facility"
          ? max > 5
            ? 0.8
            : 0.54
          : level.slug === "overgrown_hamlet"
            ? min < 0.6
              ? 0.85
              : 1.05
            : 0.68;
      const group = new T.Group();
      group.position.set(w.x + w.w / 2, 0, w.z + w.d / 2);
      // Glacier bunker facade at the spawn terrace and matching vault walls.
      // These are front-facing metal panels in the source map, not cliffs.
      const vaultFacade =
        level.slug === "icy_vaults" &&
        w.w > 2 &&
        w.d >= 1.5 &&
        w.d < 2.6 &&
        ((w.x > 36 && w.x < 38 && w.z > 17 && w.z < 18) ||
          (w.x > 12 && w.x < 22 && w.z > 28 && w.z < 32));
      if (architecture || vaultFacade) {
        this.structureBlock(
          group,
          w,
          vaultFacade ? 0.95 : h,
          level,
          this.groundMaterial,
          wall,
          cap,
        );
      } else if (terrain) {
        this.terrainBlock(group, w, h, naturalCap, terrainSide);
      } else {
        this.kit.piece(group, wall, 0, h / 2, 0, w.w * 0.96, h, w.d * 0.96);
        this.kit.piece(
          group,
          cap,
          0,
          h + 0.05,
          0,
          w.w * 0.99,
          0.12,
          w.d * 0.99,
        );
      }
      if (!terrain && !architecture && min < 1.0) {
        const alongX = w.w > w.d,
          count = Math.max(1, Math.floor(max / 1.1));
        for (let i = 0; i < count; i++) {
          const t = ((i + 0.5) * max) / count - max / 2;
          this.kit.piece(
            group,
            cap,
            alongX ? t : 0,
            h * 0.48,
            alongX ? 0 : t,
            alongX ? 0.07 : w.w,
            h * 0.9,
            alongX ? w.d : 0.07,
          );
        }
      }
      // Extend foundations to the lowest corner so long walls meet sloping terrain.
      const center = land.height(group.position.x, group.position.z);
      const footing =
        center -
        Math.min(
          ...[w.x, w.x + w.w].flatMap((x) =>
            [w.z, w.z + w.d].map((z) => land.height(x, z)),
          ),
        );
      if (footing > 0.08)
        this.kit.piece(
          group,
          wall,
          0,
          -footing / 2,
          0,
          w.w * (terrain && !vaultFacade ? 0.67 : 0.93),
          footing + 0.06,
          w.d * (terrain && !vaultFacade ? 0.67 : 0.93),
        );
      this.addOccluder(group);
    }
    for (const prop of scenery[level.slug] ?? []) {
      const group = makeScenery(
        this.kit,
        prop.kind,
        prop.x,
        prop.z,
        prop.scale,
      );
      if (prop.kind === "console" || prop.kind === "reactor") {
        const bounds = new T.Box3().setFromObject(group);
        const samples = [bounds.min.x, bounds.max.x].flatMap((x) =>
          [bounds.min.z, bounds.max.z].map((z) => land.height(x, z)),
        );
        const top = Math.max(land.height(prop.x, prop.z), ...samples);
        const depth = top - Math.min(...samples);
        if (depth > 0.04) {
          const scale = group.scale.x;
          group.position.y = top - land.height(prop.x, prop.z);
          this.kit.piece(
            group,
            "#394553",
            0,
            -depth / (2 * scale),
            0,
            (bounds.max.x - bounds.min.x) / scale,
            depth / scale + 0.02,
            (bounds.max.z - bounds.min.z) / scale,
            prop.kind === "reactor" ? "cylinder" : "box",
          );
        }
      }
      this.addOccluder(group);
    }
    this.player = makeActor(this.kit, "player", level.player.x, level.player.z);
    this.player.root.scale.setScalar(0.71);
    this.scene.add(this.player.root);
  }

  /** Sample a small copy of the source map once at load time. Blue water and ravines stay flat. */
  private ravineMask(texture: T.Texture, level: Level) {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = 400;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    if (!ctx || !(texture.image instanceof HTMLImageElement)) return null;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(texture.image, 0, 0, 400, 400);
    const data = ctx.getImageData(0, 0, 400, 400).data;
    return (w: Wall) => {
      let blue = 0,
        total = 0;
      for (let rows = 0; rows < 13; rows++)
        for (let cols = 0; cols < 13; cols++) {
          const x = Math.floor(
            ((w.x + ((cols + 0.5) * w.w) / 13) / level.width) * 400,
          );
          const z = Math.floor(
            ((w.z + ((rows + 0.5) * w.d) / 13) / level.depth) * 400,
          );
          if (x < 0 || x >= 400 || z < 0 || z >= 400) continue;
          const index = (z * 400 + x) * 4,
            r = data[index]!,
            g = data[index + 1]!,
            b = data[index + 2]!;
          total++;
          if (b > r + 5 && b > g + 4 && r < 95) blue++;
        }
      return total > 0 && blue / total > 0.26;
    };
  }

  /** A roof or façade plane samples the matching piece of original pixel artwork. */
  private mapPanel(
    group: T.Group,
    width: number,
    height: number,
    source: Wall,
    level: Level,
    material: T.Material,
    position: T.Vector3,
    rx = 0,
    ry = 0,
  ) {
    const geometry = new T.PlaneGeometry(width, height);
    const uv = geometry.getAttribute("uv");
    for (let i = 0; i < uv.count; i++)
      uv.setXY(
        i,
        (source.x + uv.getX(i) * source.w) / level.width,
        1 - (source.z + (1 - uv.getY(i)) * source.d) / level.depth,
      );
    const mesh = new T.Mesh(geometry, material);
    mesh.position.copy(position);
    mesh.rotation.set(rx, ry, 0);
    mesh.receiveShadow = true;
    mesh.castShadow = true;
    group.add(mesh);
    this.terrainGeometries.push(geometry);
  }

  private structureBlock(
    group: T.Group,
    w: Wall,
    h: number,
    level: Level,
    material: T.Material,
    wall: string,
    cap: string,
  ) {
    const temple = level.slug === "overgrown_hamlet",
      vault = level.slug === "icy_vaults";
    const isFacade = (temple && w.w > w.d && w.d > 0.7) || vault;
    const width = w.w * 0.96,
      depth = w.d * 0.96;
    this.kit.piece(group, wall, 0, h / 2, 0, width, h, depth);
    // A slim stepped cornice, topped by the original paint rather than a plain cap.
    this.kit.piece(
      group,
      cap,
      0,
      h - 0.07,
      0,
      width * 1.025,
      0.12,
      depth * 1.025,
    );
    const source =
      temple && isFacade
        ? {
            x: w.x + 0.12,
            z: w.z + Math.min(0.72, w.d * 0.28),
            w: w.w - 0.24,
            d: Math.min(0.28, w.d * 0.2),
          }
        : isFacade
          ? { ...w, d: Math.min(0.48, w.d) }
          : w;
    if (vault) {
      this.kit.piece(
        group,
        "#9fb5c2",
        0,
        h + 0.03,
        0,
        width * 1.025,
        0.07,
        depth * 1.025,
      );
      for (let x = -width / 2 + 0.75; x < width / 2; x += 1)
        this.kit.piece(group, "#849aaa", x, h + 0.07, 0, 0.04, 0.025, depth);
    } else
      this.mapPanel(
        group,
        width * 1.025,
        depth * 1.025,
        source,
        level,
        material,
        new T.Vector3(0, h + 0.003, 0),
        -Math.PI / 2,
      );
    if (isFacade) {
      // Original hand-painted stone courses, doors and metal shutters on the two broad faces.
      for (const side of [-1, 1])
        this.mapPanel(
          group,
          width,
          h * 0.85,
          w,
          level,
          material,
          new T.Vector3(0, h * 0.46, depth * 0.5 * side + side * 0.004),
          0,
          side < 0 ? Math.PI : 0,
        );
    } else {
      // Shallow geometric seams provide a visible masonry/metal scale on bare sides.
      const seam = temple ? "#58584d" : "#242d42";
      this.kit.piece(
        group,
        seam,
        0,
        h * 0.32,
        0,
        width + 0.015,
        0.022,
        depth + 0.015,
      );
      this.kit.piece(
        group,
        seam,
        0,
        h * 0.62,
        0,
        width + 0.015,
        0.022,
        depth + 0.015,
      );
      if (w.w >= w.d) {
        for (let x = -width / 2 + 0.5; x < width / 2 - 0.1; x += 1)
          for (const z of [-depth / 2, depth / 2])
            this.kit.piece(group, seam, x, h * 0.47, z, 0.025, h * 0.29, 0.018);
      } else {
        for (let z = -depth / 2 + 0.5; z < depth / 2 - 0.1; z += 1)
          for (const x of [-width / 2, width / 2])
            this.kit.piece(group, seam, x, h * 0.47, z, 0.018, h * 0.29, 0.025);
      }
    }
  }

  /** Chamfered stone shelves and glacier ledges with a faceted crown. */
  private terrainBlock(
    group: T.Group,
    w: Wall,
    h: number,
    topMaterial: T.Material,
    sideMaterial: T.Material,
  ) {
    const a = w.w * 0.5,
      b = w.d * 0.5,
      k = Math.min(0.42, a * 0.32, b * 0.32);
    const ring = [
      [-a + k, -b],
      [a - k, -b],
      [a, -b + k],
      [a, b - k],
      [a - k, b],
      [-a + k, b],
      [-a, b - k],
      [-a, -b + k],
    ];
    const coords: number[] = [],
      colors: number[] = [],
      top: number[] = [];
    const shade = (i: number, j: number) =>
      0.76 + ((i * 7 + j * 17) % 11) * 0.033;
    for (let i = 0; i < ring.length; i++) {
      const j = (i + 1) % ring.length;
      for (let tier = 0; tier < 2; tier++) {
        const lower = tier === 0 ? 0 : h * 0.44,
          upper = tier === 0 ? h * 0.44 : h;
        const ls = tier === 0 ? 1 : 0.91,
          us = tier === 0 ? 0.91 : 0.82;
        const p = [ring[i]![0]! * ls, lower, ring[i]![1]! * ls],
          q = [ring[j]![0]! * ls, lower, ring[j]![1]! * ls];
        const r = [ring[i]![0]! * us, upper, ring[i]![1]! * us],
          t = [ring[j]![0]! * us, upper, ring[j]![1]! * us];
        coords.push(...p, ...r, ...q, ...q, ...r, ...t);
        for (let c = 0; c < 6; c++)
          colors.push(shade(i, tier), shade(i, tier), shade(i, tier));
      }
      for (const p of [
        [0, 0],
        ring[j]!.map((n) => n * 0.82),
        ring[i]!.map((n) => n * 0.82),
      ]) {
        const crown = p[0] === 0 && p[1] === 0 ? Math.min(0.38, h * 0.34) : 0;
        top.push(p[0]!, h + crown, p[1]!);
      }
    }
    const geometry = new T.BufferGeometry();
    geometry.setAttribute("position", new T.Float32BufferAttribute(coords, 3));
    geometry.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
    geometry.computeVertexNormals();
    const cap = new T.BufferGeometry();
    cap.setAttribute("position", new T.Float32BufferAttribute(top, 3));
    cap.computeVertexNormals();
    for (const [geo, mat] of [
      [geometry, sideMaterial],
      [cap, topMaterial],
    ] as const) {
      const mesh = new T.Mesh(geo, mat);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      group.add(mesh);
      this.terrainGeometries.push(geo);
    }
  }

  private addOccluder(group: T.Object3D) {
    group.position.y += this.landscape!.height(
      group.position.x,
      group.position.z,
    );
    const solid = footprint(group);
    if (solid) this.solids.push(solid);
    this.scene.add(group);
    this.occluders.push({ group, bounds: new T.Box3().setFromObject(group) });
  }

  private resize() {
    const clientWidth = Math.max(1, this.canvas.clientWidth),
      clientHeight = Math.max(1, this.canvas.clientHeight);
    const aspect = clientWidth / clientHeight;
    const height = Math.max(
      1,
      Math.min(480, Math.round(clientHeight), Math.round(850 / aspect)),
    );
    const width = Math.round(height * aspect);
    if (this.width === width && this.height === height) return;
    this.width = width;
    this.height = height;
    this.renderer.setSize(width, height, false);
    this.camera.aspect = aspect;
    this.camera.updateProjectionMatrix();
  }

  private makeEffect(effect: Effect): EffectMesh {
    const group = new T.Group();
    group.position.set(
      effect.x,
      this.landscape!.height(effect.x, effect.z),
      effect.z,
    );
    let corpse: ActorRig | undefined;
    if (effect.kind === "death") {
      corpse = makeActor(this.kit, effect.enemyKind ?? "BlueOrc", 0, 0);
      corpse.root.scale.setScalar(0.71);
      corpse.root.rotation.y = -effect.yaw;
      group.add(corpse.root);
    } else if (effect.kind === "muzzle") {
      const muzzle = this.kit.piece(
        group,
        "#ffdb82",
        0,
        0.65,
        0,
        0.29,
        0.24,
        0.65,
        "oct",
        true,
      );
      muzzle.rotation.y = -effect.yaw;
    } else if (effect.kind === "explosion") {
      this.kit.piece(
        group,
        "#e87c39",
        0,
        0.36,
        0,
        1.7,
        0.8,
        1.7,
        "sphere",
        true,
      );
      this.kit.piece(group, "#ffe58d", 0, 0.57, 0, 1.0, 1.0, 1.0, "oct", true);
      for (let i = 0; i < 7; i++) {
        const a = (i * Math.PI * 2) / 7;
        this.kit.piece(
          group,
          "#ffc56d",
          Math.sin(a) * 0.9,
          0.25,
          Math.cos(a) * 0.9,
          0.36,
          0.48,
          0.36,
          "oct",
          true,
        );
      }
    } else {
      for (let i = 0; i < 4; i++) {
        const spark = this.kit.piece(
          group,
          i % 2 ? "#ffc668" : "#ffe8bc",
          Math.sin(i * 1.6) * 0.16,
          0.65,
          Math.cos(i * 1.6) * 0.16,
          0.1,
          0.34,
          0.1,
          "oct",
          true,
        );
        spark.rotation.z = i * 0.83;
      }
    }
    this.scene.add(group);
    return { group, corpse };
  }

  private updateEffects(sim: Simulation) {
    const ids = new Set<number>();
    for (const effect of sim.effects) {
      ids.add(effect.id);
      let visual = this.effects.get(effect.id);
      if (!visual) {
        visual = this.makeEffect(effect);
        this.effects.set(effect.id, visual);
        if (effect.kind === "muzzle" && this.player) this.player.recoil = 1;
      }
      if (effect.kind === "death" && visual.corpse) {
        const fall = Math.min(1, (2 - effect.life) / 0.32);
        visual.corpse.body.rotation.x = (-Math.PI / 2) * fall;
        visual.corpse.body.position.y = 0.08 * (1 - fall);
      } else if (effect.kind === "explosion") {
        const radius = (WEAPONS[effect.weapon - 1]?.blast ?? 2.2) * 0.56;
        visual.group.scale.setScalar(
          0.28 + Math.sin(((0.45 - effect.life) / 0.45) * Math.PI) * radius,
        );
      } else if (effect.kind === "impact")
        visual.group.scale.setScalar(0.65 + (0.12 - effect.life) * 4);
    }
    for (const [id, visual] of this.effects)
      if (!ids.has(id)) {
        this.scene.remove(visual.group);
        this.effects.delete(id);
      }
  }

  draw(sim: Simulation, yaw: number, dt: number, reducedMotion: boolean) {
    if (!this.player || this.disposed) return;
    dt = Math.min(0.1, Math.max(0, dt));
    this.time += dt;
    this.resize();
    this.updateEffects(sim);
    const player = sim.player;
    equip(this.kit, this.player, sim.weapon);
    poseActor(
      this.player,
      player.x,
      player.z,
      player.yaw,
      player.hit,
      dt,
      reducedMotion,
    );
    const land = this.landscape!;
    const playerY = land.height(player.x, player.z);
    this.player.root.position.y = playerY;
    if (player.hp <= 0) {
      this.death = Math.min(1, this.death + dt * 3);
      this.player.body.rotation.x = (-this.death * Math.PI) / 2;
    }
    const ids = new Set<number>();
    for (const enemy of sim.enemies) {
      ids.add(enemy.id);
      let rig = this.enemies.get(enemy.id);
      if (!rig) {
        rig = makeActor(this.kit, enemy.kind, enemy.x, enemy.z);
        rig.root.scale.setScalar(0.75);
        this.enemies.set(enemy.id, rig);
        this.scene.add(rig.root);
      }
      poseActor(
        rig,
        enemy.x,
        enemy.z,
        enemy.yaw,
        enemy.hit,
        dt,
        reducedMotion,
        enemy.attack > 0,
      );
      rig.root.position.y = land.height(enemy.x, enemy.z);
    }
    for (const [id, rig] of this.enemies)
      if (!ids.has(id)) {
        this.scene.remove(rig.root);
        this.enemies.delete(id);
      }
    ids.clear();
    for (const shot of sim.shots) {
      ids.add(shot.id);
      let mesh = this.shots.get(shot.id);
      if (!mesh) {
        mesh = this.kit.piece(
          this.scene,
          shot.weapon >= 6 ? "#ff9f43" : "#ffe5a0",
          0,
          0,
          0,
          shot.weapon >= 6 ? 0.16 : 0.055,
          shot.weapon >= 6 ? 0.14 : 0.055,
          shot.weapon >= 6 ? 0.48 : 0.37,
          "oct",
          true,
        );
        mesh.castShadow = false;
        this.shots.set(shot.id, mesh);
      }
      mesh.position.set(shot.x, land.height(shot.x, shot.z) + 0.68, shot.z);
      mesh.rotation.y = -shot.yaw;
    }
    for (const [id, mesh] of this.shots)
      if (!ids.has(id)) {
        this.scene.remove(mesh);
        this.shots.delete(id);
      }
    // Follow with a fixed elevation and damped offset. No roll or bob while
    // aiming, which preserves the movement/aim axes across camera rotations.
    const fx = Math.sin(yaw),
      fz = -Math.cos(yaw);
    this.desiredCamera.set(
      player.x - fx * 6.0,
      playerY + 4.9,
      player.z - fz * 6.0,
    );
    this.desiredCamera.y = Math.max(
      this.desiredCamera.y,
      land.height(this.desiredCamera.x, this.desiredCamera.z) + 1.4,
    );
    this.desiredTarget.set(
      player.x + fx * 1.7,
      playerY + 0.7,
      player.z + fz * 1.7,
    );
    // A crest between the chase camera and a nearby target can reverse mouse
    // aim. Lift the eye enough to see the ground immediately around the actor.
    for (const lead of [0, 1.8]) {
      const x = player.x + fx * lead,
        z = player.z + fz * lead,
        y = land.height(x, z);
      for (let t = 0.12; t < 1; t += 0.08) {
        const sx = x + (this.desiredCamera.x - x) * t,
          sz = z + (this.desiredCamera.z - z) * t;
        this.desiredCamera.y = Math.max(
          this.desiredCamera.y,
          y + (land.height(sx, sz) - y) / t + 0.5,
        );
      }
    }
    const maxEye = playerY + 8;
    if (this.desiredCamera.y > maxEye) {
      // Keep the viewing angle over a steep bank with a shorter boom.
      const scale = (maxEye - playerY) / (this.desiredCamera.y - playerY);
      this.desiredCamera.x =
        player.x + (this.desiredCamera.x - player.x) * scale;
      this.desiredCamera.z =
        player.z + (this.desiredCamera.z - player.z) * scale;
      this.desiredCamera.y = maxEye;
    }
    if (!this.cameraReady) {
      this.camera.position.copy(this.desiredCamera);
      this.cameraTarget.copy(this.desiredTarget);
      this.cameraReady = true;
    }
    const a = 1 - Math.exp(-dt * 15);
    this.camera.position.lerp(this.desiredCamera, a);
    this.cameraTarget.lerp(this.desiredTarget, a);
    if (player.hit > this.previousHit + 0.03) this.shake = 0.12;
    this.previousHit = player.hit;
    this.shake = Math.max(0, this.shake - dt * 0.6);
    this.lookAt.copy(this.cameraTarget);
    if (!reducedMotion) {
      this.lookAt.x += Math.sin(this.time * 72) * this.shake;
      this.lookAt.y += Math.cos(this.time * 58) * this.shake;
    }
    this.sky?.position.copy(this.camera.position);
    this.camera.lookAt(this.lookAt);
    this.camera.updateMatrixWorld();
    if (this.fill)
      this.fill.position.set(player.x, playerY + 2.2, player.z + 0.6);
    if (this.sun) {
      this.sun.position.set(player.x - 5, playerY + 13, player.z - 6);
      this.sun.target.position.set(player.x, playerY, player.z);
      this.sun.target.updateMatrixWorld();
    }
    // Any architecture between the camera and the player is cut away rather
    // than hiding the player. Physics remains independent of this visual cut.
    this.aimPoint.set(player.x, playerY + 0.7, player.z);
    this.viewRay.origin.copy(this.camera.position);
    this.viewRay.direction
      .copy(this.aimPoint)
      .sub(this.camera.position)
      .normalize();
    const distance = this.camera.position.distanceTo(this.aimPoint);
    for (const o of this.occluders) {
      const intersects = this.viewRay.intersectBox(o.bounds, this.rayHit);
      o.group.visible =
        !intersects || this.rayHit.distanceTo(this.camera.position) >= distance;
    }
    this.batches.update(this.scene);
    this.renderer.render(this.scene, this.camera);
  }

  aim(sim: Simulation, ndcX: number, ndcY: number): { x: number; z: number } {
    if (!this.cameraReady)
      return { x: Math.sin(sim.player.yaw), z: -Math.cos(sim.player.yaw) };
    this.raycaster.setFromCamera(new T.Vector2(ndcX, ndcY), this.camera);
    // Intersect the same triangles the player sees. Limit work to the near
    // heightfield along the ray; refine its first crossing on the surface.
    const ray = this.raycaster.ray,
      land = this.landscape!;
    let near = 0,
      far = 0;
    for (far = 0.25; far <= 95; far += 0.25) {
      ray.at(far, this.aimPoint);
      if (this.aimPoint.y <= land.height(this.aimPoint.x, this.aimPoint.z))
        break;
      near = far;
    }
    if (far <= 95)
      for (let i = 0; i < 10; i++) {
        const mid = (near + far) / 2;
        ray.at(mid, this.aimPoint);
        if (this.aimPoint.y > land.height(this.aimPoint.x, this.aimPoint.z))
          near = mid;
        else far = mid;
      }
    // Aiming at a raised torso should select that actor before the terrain behind it.
    this.raycaster.layers.set(PART_LAYER);
    this.raycaster.far = far;
    let nearest = far,
      target: (typeof sim.enemies)[number] | undefined;
    for (const enemy of sim.enemies) {
      const rig = this.enemies.get(enemy.id);
      if (
        !rig ||
        ray.distanceSqToPoint(
          this.aimPoint.set(
            enemy.x,
            land.height(enemy.x, enemy.z) + 0.65,
            enemy.z,
          ),
        ) > 2.25
      )
        continue;
      const hits = this.raycaster.intersectObject(rig.body, true);
      const hit = hits.find((h) => h.object.visible && h.object !== rig.flash);
      if (hit && hit.distance < nearest) {
        nearest = hit.distance;
        target = enemy;
      }
    }
    const intersection = target ?? ray.at(far, this.aimPoint);
    const x = intersection.x - sim.player.x,
      z = intersection.z - sim.player.z,
      length = Math.hypot(x, z);
    return length > 0.00001
      ? { x: x / length, z: z / length }
      : { x: Math.sin(sim.player.yaw), z: -Math.cos(sim.player.yaw) };
  }

  /** Read-only projection in viewport client coordinates; ground-plane inverse of aim(). */
  project(x: number, z: number): { x: number; y: number } {
    const point = new T.Vector3(
      x,
      this.landscape?.height(x, z) ?? 0,
      z,
    ).project(this.camera);
    const bounds = this.canvas.getBoundingClientRect();
    return {
      x: bounds.left + (point.x + 1) * bounds.width * 0.5,
      y: bounds.top + (1 - point.y) * bounds.height * 0.5,
    };
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    this.generation++;
    this.clear();
    this.renderer.dispose();
  }
}
