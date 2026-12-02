import * as T from "three";
import { PART_LAYER } from "./batches";
import type { SceneryKind } from "./scenery";

/** Shared immutable geometry/materials keep the low-poly scene inexpensive. */
export class MeshKit {
  private geometries = new Map<string, T.BufferGeometry>();
  private materials = new Map<string, T.MeshStandardMaterial>();

  private geometry(shape: string): T.BufferGeometry {
    let geometry = this.geometries.get(shape);
    if (!geometry) {
      geometry =
        shape === "box"
          ? new T.BoxGeometry(1, 1, 1)
          : shape === "cone"
            ? new T.ConeGeometry(0.5, 1, 6)
            : shape === "cylinder"
              ? new T.CylinderGeometry(0.5, 0.5, 1, 8)
              : shape === "ring"
                ? new T.TorusGeometry(0.48, 0.055, 4, 12)
                : shape === "oct"
                  ? new T.OctahedronGeometry(0.5)
                  : new T.IcosahedronGeometry(0.5, 1);
      this.geometries.set(shape, geometry);
    }
    return geometry;
  }

  piece(
    parent: T.Object3D,
    color: string,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    shape = "box",
    glow = false,
  ): T.Mesh {
    const key = `${color}:${glow}`;
    let material = this.materials.get(key);
    if (!material) {
      material = new T.MeshStandardMaterial({
        color,
        flatShading: true,
        roughness: 0.92,
        emissive: glow ? color : 0,
        emissiveIntensity: glow ? 0.9 : 0,
      });
      this.materials.set(key, material);
    }
    const mesh = new T.Mesh(this.geometry(shape), material);
    mesh.layers.set(PART_LAYER);
    mesh.position.set(x, y, z);
    mesh.scale.set(w, h, d);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
    return mesh;
  }

  dispose() {
    this.geometries.forEach((g) => g.dispose());
    this.materials.forEach((m) => m.dispose());
  }
}

export interface ActorRig {
  root: T.Group;
  body: T.Group;
  arms: T.Group[];
  legs: T.Group[];
  gun: T.Group;
  kind: string;
  phase: number;
  previousX: number;
  previousZ: number;
  moving: boolean;
  recoil: number;
  weapon: number;
  flash: T.Mesh;
}

/** Exaggerate the silhouettes and color breaks for the pixel-scale chase view. */
export function equip(kit: MeshKit, rig: ActorRig, weapon: number) {
  if (rig.weapon === weapon) return;
  rig.weapon = weapon;
  rig.gun.clear();
  const p = kit.piece.bind(kit, rig.gun);
  const iron = "#424655",
    silver = "#a5b2bd",
    wood = "#a36645",
    brass = "#e0ac64";
  const tube = (
    color: string,
    z: number,
    length: number,
    radius: number,
    x = 0,
    y = 0.05,
  ) => {
    const mesh = p(color, x, y, z, radius, length, radius, "cylinder");
    mesh.rotation.x = Math.PI / 2;
  };
  const block = (
    color: string,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
  ) => p(color, 0, y, z, w, h, d);
  block(wood, -0.12, 0, 0.15, 0.3, 0.21).rotation.x = -0.22;
  switch (weapon) {
    case 1:
      tube(silver, -0.39, 0.45, 0.15);
      tube(brass, -0.16, 0.24, 0.3);
      block(iron, 0.17, -0.17, 0.14, 0.07, 0.34);
      break;
    case 2:
      block(iron, 0, -0.24, 0.21, 0.15, 0.64);
      block(silver, 0.1, -0.25, 0.19, 0.13, 0.68);
      block("#655065", -0.06, -0.17, 0.16, 0.11, 0.27);
      break;
    case 3:
      block("#bd9b58", 0.04, -0.3, 0.25, 0.24, 0.78);
      block("#806b4d", 0.02, 0.2, 0.2, 0.19, 0.39);
      tube(iron, -0.9, 0.51, 0.12);
      block(iron, -0.18, -0.32, 0.14, 0.28, 0.19);
      block(iron, 0.22, -0.29, 0.15, 0.12, 0.18);
      break;
    case 4:
      block(wood, 0, 0.2, 0.19, 0.24, 0.48).rotation.x = 0.14;
      block(iron, 0.07, -0.29, 0.2, 0.2, 0.7);
      block(wood, 0.05, -0.67, 0.23, 0.2, 0.34);
      tube(iron, -0.96, 0.48, 0.12);
      block(iron, -0.17, -0.31, 0.14, 0.3, 0.22).rotation.x = -0.36;
      block(iron, -0.32, -0.4, 0.14, 0.14, 0.21).rotation.x = -0.65;
      break;
    case 5:
      block(wood, -0.01, 0.22, 0.22, 0.22, 0.52).rotation.x = 0.16;
      block(silver, 0.04, -0.18, 0.23, 0.22, 0.42);
      tube(iron, -0.78, 0.95, 0.16);
      tube("#786f65", -0.71, 0.72, 0.13, 0, -0.08);
      block(wood, -0.07, -0.62, 0.23, 0.16, 0.3);
      break;
    case 6:
      tube("#56684f", -0.38, 1.15, 0.31);
      tube(brass, 0.2, 0.12, 0.39);
      tube("#978054", -0.59, 0.36, 0.36);
      p("#afbc73", 0, 0.05, -1.04, 0.37, 0.53, 0.37, "cone").rotation.x =
        -Math.PI / 2;
      block(iron, 0.25, -0.32, 0.1, 0.15, 0.15);
      break;
    default:
      block(iron, 0, 0.22, 0.22, 0.23, 0.4);
      tube("#627582", -0.36, 0.45, 0.52);
      tube(silver, -0.62, 0.09, 0.48);
      tube(iron, -0.83, 0.41, 0.24);
      for (let i = 0; i < 6; i++) {
        const angle = (i * Math.PI) / 3;
        tube(
          "#b28a5d",
          -0.38,
          0.43,
          0.1,
          0.24 * Math.cos(angle),
          0.05 + 0.24 * Math.sin(angle),
        );
      }
      break;
  }
}

export function makeActor(
  kit: MeshKit,
  kind: string,
  x: number,
  z: number,
): ActorRig {
  const root = new T.Group(),
    body = new T.Group();
  root.add(body);
  root.position.set(x, 0, z);
  const arms: T.Group[] = [],
    legs: T.Group[] = [];
  const gun = new T.Group();
  const p = kit.piece.bind(kit, body);
  const isPlayer = kind.toLowerCase() === "player";
  const slime = kind.toLowerCase().includes("slime"),
    plant = kind.toLowerCase().includes("plant");
  if (slime) {
    const magma = kind.toLowerCase().includes("magma");
    p(magma ? "#544035" : "#638fe2", 0, 0.38, 0, 0.95, 0.88, 0.85, "sphere");
    p(magma ? "#614637" : "#8cb5fc", 0.1, 0.62, 0.05, 0.48, 0.32, 0.45, "oct");
    for (const side of [-1, 1]) {
      p(
        magma ? "#ffd36b" : "#fa416a",
        side * 0.19,
        0.39,
        -0.37,
        0.14,
        0.18,
        0.12,
        "sphere",
        true,
      );
      p(
        magma ? "#f4a237" : "#87ceeb",
        side * 0.43,
        0.18,
        0,
        0.32,
        0.24,
        0.43,
        "sphere",
      );
    }
    p(
      magma ? "#ffac32" : "#86d6df",
      0.12,
      0.99,
      0.05,
      0.22,
      0.39,
      0.18,
      "oct",
      true,
    );
  } else if (plant) {
    const purple = kind.toLowerCase().includes("purple"),
      blue = kind.toLowerCase().includes("blue");
    const petal = purple ? "#a642aa" : blue ? "#428fbb" : "#be442f";
    p("#477944", 0, 0.39, 0, 0.23, 0.78, 0.24, "cylinder");
    for (let i = 0; i < 5; i++) {
      const a = (i * Math.PI * 2) / 5;
      const leaf = p(
        "#47783d",
        Math.sin(a) * 0.36,
        0.14,
        Math.cos(a) * 0.36,
        0.33,
        0.12,
        0.54,
        "oct",
      );
      leaf.rotation.y = a;
      const lobe = p(
        petal,
        Math.sin(a) * 0.33,
        1.14,
        Math.cos(a) * 0.33,
        0.34,
        0.68,
        0.42,
        "oct",
      );
      lobe.rotation.z = Math.sin(a) * 0.58;
      lobe.rotation.x = Math.cos(a) * 0.58;
    }
    p(
      purple ? "#714ce6" : blue ? "#e4b74e" : "#f4bf55",
      0,
      1.04,
      -0.11,
      0.69,
      0.72,
      0.61,
      "sphere",
      purple,
    );
    p("#3e3840", 0, 1.0, -0.42, 0.26, 0.23, 0.08);
    for (const side of [-1, 1])
      p("#f5dc93", side * 0.16, 1.04, -0.44, 0.08, 0.12, 0.06, "cone");
  } else {
    const blue = kind.toLowerCase().includes("blue");
    const skin = isPlayer ? "#d99a91" : blue ? "#438f9c" : "#95ac3e";
    const shirt = isPlayer ? "#424680" : blue ? "#344b58" : "#536339";
    const trousers = isPlayer ? "#303040" : "#403f33";
    const headWidth = isPlayer ? 0.48 : 0.62;
    p(trousers, 0, 0.58, 0, 0.46, 0.24, 0.32);
    p(shirt, 0, 0.97, 0, 0.6, 0.56, 0.38);
    p(isPlayer ? "#8b506b" : "#98633d", 0, 0.72, 0, 0.62, 0.09, 0.41);
    p(skin, 0, 1.43, 0, headWidth, 0.47, 0.43);
    if (isPlayer) {
      p("#362a52", 0, 1.64, 0.04, 0.53, 0.24, 0.49);
      p("#44365e", -0.07, 1.79, 0.06, 0.34, 0.21, 0.35, "oct");
      p("#382e55", 0, 1.47, 0.18, 0.55, 0.38, 0.12);
      p("#79415f", 0, 1.22, -0.17, 0.48, 0.14, 0.22);
      p("#d69e87", 0, 1.39, -0.23, 0.31, 0.13, 0.05);
    } else {
      if (blue) {
        p("#e58c40", 0, 1.19, -0.15, 0.59, 0.1, 0.26);
        p("#2f667e", 0, 1.68, 0, 0.65, 0.16, 0.51, "sphere");
        p("#ea6e3c", 0, 1.77, 0, 0.16, 0.29, 0.38, "oct");
      }
      for (const side of [-1, 1]) {
        p(skin, side * 0.37, 1.47, 0, 0.29, 0.15, 0.19, "oct");
        const tusk = p(
          "#ebd7a3",
          side * 0.18,
          1.28,
          -0.23,
          0.1,
          0.22,
          0.11,
          "cone",
        );
        tusk.rotation.z = side * 0.25;
      }
    }
    for (const side of [-1, 1]) {
      p("#24232d", side * 0.13, 1.49, -0.226, 0.09, 0.08, 0.045);
      const leg = new T.Group();
      leg.position.set(side * 0.15, 0.59, 0);
      body.add(leg);
      legs.push(leg);
      kit.piece(leg, trousers, 0, -0.2, 0, 0.22, 0.4, 0.23);
      kit.piece(leg, "#313137", 0, -0.48, -0.05, 0.24, 0.15, 0.35);
      const arm = new T.Group();
      arm.position.set(side * 0.37, 1.15, 0);
      body.add(arm);
      arms.push(arm);
      kit.piece(arm, shirt, 0, -0.12, 0, 0.22, 0.29, 0.24);
      kit.piece(arm, skin, 0, -0.37, 0, 0.17, 0.27, 0.19);
    }
    if (isPlayer) {
      gun.position.set(0.28, 0.92, -0.4);
      body.add(gun);
    } else {
      const axe = kit.piece(
        arms[0],
        "#825635",
        0,
        -0.57,
        -0.08,
        0.09,
        0.73,
        0.09,
      );
      axe.rotation.x = -0.28;
      kit.piece(
        arms[0],
        blue ? "#c5ba93" : "#907247",
        0,
        -0.81,
        -0.2,
        0.32,
        0.19,
        0.13,
        "oct",
      );
    }
  }
  const flash = kit.piece(
    body,
    "#ff675f",
    0,
    0.05,
    0,
    1.25,
    0.07,
    1.25,
    "cylinder",
    true,
  );
  flash.visible = false;
  const rig = {
    root,
    body,
    arms,
    legs,
    gun,
    kind,
    phase: 0,
    previousX: x,
    previousZ: z,
    moving: false,
    recoil: 0,
    weapon: 0,
    flash,
  };
  if (isPlayer) equip(kit, rig, 1);
  return rig;
}

export function poseActor(
  rig: ActorRig,
  x: number,
  z: number,
  yaw: number,
  hit: number,
  dt: number,
  reduced: boolean,
  attack = false,
) {
  const vx = x - rig.previousX,
    vz = z - rig.previousZ;
  const movement = Math.hypot(vx, vz);
  const speed = movement / Math.max(dt, 0.001);
  const forward =
    movement > 1e-5 ? (vx * Math.sin(yaw) - vz * Math.cos(yaw)) / movement : 0;
  const sideways =
    movement > 1e-5 ? (vx * Math.cos(yaw) + vz * Math.sin(yaw)) / movement : 0;
  rig.moving = speed > 0.15;
  rig.previousX = x;
  rig.previousZ = z;
  rig.root.position.set(x, 0, z);
  rig.root.rotation.y = -yaw;
  rig.phase += dt * (rig.moving ? Math.min(16, speed * 3 + 6) : 4);
  const step = rig.moving ? Math.sin(rig.phase) * 0.8 : 0;
  const player = rig.kind.toLowerCase() === "player";
  for (let i = 0; i < rig.legs.length; i++) {
    const swing = step * (i === 0 ? 1 : -1);
    rig.legs[i].rotation.x = swing * (Math.abs(forward) * 0.85 + 0.15);
    rig.legs[i].rotation.z = swing * sideways * 0.54;
  }
  for (let i = 0; i < rig.arms.length; i++)
    rig.arms[i].rotation.x = player
      ? 1.2 - (i === 0 ? 0.15 : 0) - rig.recoil * 0.45
      : attack
        ? 1.3 + Math.sin(rig.phase * 2) * 0.5
        : -step * 0.8 * (i === 0 ? 1 : -1);
  rig.body.position.y = reduced
    ? 0
    : rig.moving
      ? Math.abs(Math.sin(rig.phase)) * 0.07
      : Math.sin(rig.phase) * 0.015;
  const slime = rig.kind.toLowerCase().includes("slime");
  rig.body.scale.y = slime && !reduced ? 1 + Math.sin(rig.phase) * 0.17 : 1;
  rig.body.scale.x = slime && !reduced ? 1 - Math.sin(rig.phase) * 0.1 : 1;
  rig.body.rotation.x =
    !reduced && attack ? -0.13 : !reduced && rig.moving ? -forward * 0.06 : 0;
  rig.body.rotation.z = !reduced && rig.moving ? -sideways * 0.07 : 0;
  rig.gun.position.z = -0.4 + rig.recoil * 0.14;
  rig.gun.rotation.x = -rig.recoil * 0.22;
  rig.recoil = Math.max(0, rig.recoil - dt * 7);
  rig.flash.visible = hit > 0;
}

/** Raised, solid silhouettes over the original map artwork. */
export function makeScenery(
  kit: MeshKit,
  kind: SceneryKind,
  x: number,
  z: number,
  scale: number,
) {
  const group = new T.Group();
  group.position.set(x, 0, z);
  group.scale.setScalar(scale);
  const p = kit.piece.bind(kit, group);
  switch (kind) {
    case "rune":
    case "runeTeal": {
      // Original narrow slate marker: bevels, purple vertical runes on both broad faces.
      p("#484857", 0, 0.72, 0, 0.88, 1.44, 0.42);
      p("#555564", 0, 1.46, 0, 0.84, 0.28, 0.42, "oct");
      p("#5f5e6a", 0, 0.1, 0, 0.9, 0.18, 0.46);
      for (const face of [-1, 1]) {
        const ink = kind === "runeTeal" ? "#6bd6d8" : "#b77aca",
          z = face * 0.217;
        const stroke = (x: number, y: number, angle: number, length = 0.17) => {
          const bar = p(ink, x, y, z, 0.035, length, 0.018, "box", true);
          bar.rotation.z = angle;
        };
        for (let j = 0; j < 6; j++) {
          const y = 1.2 - j * 0.182;
          switch (j) {
            case 0:
              stroke(-0.055, y, -0.58);
              stroke(0.055, y, 0.58);
              break;
            case 1:
              stroke(-0.065, y, 0);
              stroke(0.015, y + 0.04, 0.87, 0.13);
              break;
            case 2:
              stroke(0.055, y, 0);
              stroke(0, y + 0.065, Math.PI / 2, 0.15);
              stroke(0.005, y - 0.055, Math.PI / 2, 0.12);
              break;
            case 3:
              stroke(-0.055, y, 0);
              stroke(0.03, y, 0.73, 0.18);
              break;
            case 4:
              stroke(-0.043, y, -0.7);
              stroke(0.043, y, 0.7);
              stroke(0, y - 0.045, Math.PI / 2, 0.1);
              break;
            case 5:
              stroke(0, y, 0.65);
              stroke(0, y, -0.65);
              break;
          }
        }
      }
      break;
    }
    case "goldShrine": {
      // Gold idol has an arched halo, mask, folded hands and stepped plinth.
      p("#80612c", 0, 0.07, 0, 1.22, 0.14, 1.08, "cylinder");
      p("#c98b22", 0, 0.2, 0, 1.16, 0.18, 0.99, "cylinder");
      p("#f6c851", 0, 0.34, 0, 0.99, 0.16, 0.84, "cylinder");
      p("#e2a22b", 0, 0.87, 0.015, 0.63, 1.0, 0.47);
      p("#efbd3e", 0, 1.42, 0.015, 0.7, 0.42, 0.49, "sphere");
      p("#a96b19", 0, 1.14, 0, 0.57, 0.7, 0.49);
      for (const face of [-1, 1]) {
        const z = face * 0.26;
        p("#f8cc4b", 0, 1.28, z, 0.37, 0.36, 0.08, "oct");
        p("#dba143", 0, 1.39, z, 0.42, 0.1, 0.1);
        for (const side of [-1, 1]) {
          p("#8a591b", side * 0.11, 1.3, z + face * 0.04, 0.095, 0.06, 0.05);
          const hand = p(
            "#f3ba38",
            side * 0.12,
            0.95,
            z,
            0.115,
            0.32,
            0.1,
            "box",
          );
          hand.rotation.z = side * 0.3;
          p("#cc8e20", side * 0.28, 0.84, z, 0.12, 0.5, 0.12);
        }
        p("#805624", 0, 1.16, z + face * 0.07, 0.17, 0.04, 0.06);
      }
      p("#b67b23", -0.13, 0.54, -0.28, 0.14, 0.31, 0.24);
      p("#b67b23", 0.13, 0.54, -0.28, 0.14, 0.31, 0.24);
      // Small torch echoes the adjacent flame in the original landmark.
      p("#665030", -0.84, 0.23, 0, 0.12, 0.46, 0.12, "cylinder");
      p("#ab7524", -0.84, 0.51, 0, 0.25, 0.17, 0.25, "cylinder");
      p("#ff9d28", -0.84, 0.68, 0, 0.25, 0.38, 0.25, "oct", true);
      p("#fff3a0", -0.84, 0.73, -0.025, 0.13, 0.24, 0.13, "oct", true);
      break;
    }
    case "bush": {
      for (let i = 0; i < 5; i++) {
        const a = (i * Math.PI * 2) / 5;
        p(
          i % 2 ? "#869247" : "#65773a",
          Math.sin(a) * 0.34,
          0.18,
          Math.cos(a) * 0.34,
          0.75,
          0.45,
          0.62,
          "sphere",
        );
      }
      p("#98a04c", 0, 0.34, 0, 0.83, 0.46, 0.7, "sphere");
      break;
    }
    case "tree":
    case "palm": {
      const palm = kind === "palm";
      p(palm ? "#956143" : "#765638", 0, 0.95, 0, 0.34, 1.9, 0.34, "cylinder");
      if (palm) {
        for (let i = 0; i < 6; i++) {
          const a = (i * Math.PI) / 3;
          const leaf = p(
            i % 2 ? "#4f813b" : "#729e3c",
            Math.sin(a) * 0.53,
            1.98,
            Math.cos(a) * 0.53,
            0.54,
            0.25,
            1.58,
            "oct",
          );
          leaf.rotation.y = a;
          leaf.rotation.x = 0.12;
        }
      } else {
        p("#406a36", 0, 2.08, 0, 1.85, 1.52, 1.6, "sphere");
        p("#68813d", -0.48, 2.24, -0.13, 1.25, 1.18, 1.0, "sphere");
        p("#526f36", 0.43, 2.22, 0.17, 1.13, 1.21, 1.1, "sphere");
      }
      break;
    }
    case "rock":
    case "ice": {
      const ice = kind === "ice";
      p(ice ? "#6c89a5" : "#766c61", 0, 0.5, 0, 1.42, 1.12, 1.18, "sphere");
      p(ice ? "#e1f1f7" : "#a69883", 0.04, 0.9, -0.1, 1.21, 0.53, 1.06, "oct");
      if (ice) p("#8fb8d2", 0.34, 1.08, 0, 0.48, 1.42, 0.38, "oct");
      break;
    }
    case "statue":
    case "tomb": {
      p("#5d686b", 0, 0.15, 0, 1.02, 0.3, 0.96);
      p("#778389", 0, 0.52, 0, 0.66, 0.65, 0.66);
      p(
        "#889193",
        0,
        1.12,
        0,
        0.61,
        0.64,
        0.47,
        kind === "tomb" ? "box" : "oct",
      );
      if (kind === "statue")
        p("#899391", 0, 1.62, 0, 0.43, 0.46, 0.42, "sphere");
      break;
    }
    case "pillar":
    case "ruin": {
      p("#746e63", 0, 0.13, 0, 1.2, 0.26, 1.2);
      p("#8a8575", 0, 0.75, 0, 0.84, 1.2, 0.84);
      p("#a09c88", 0, 1.43, 0, 1.02, 0.21, 1.02);
      p("#74766b", 0, 1.539, 0, 0.64, 0.018, 0.64);
      p("#939184", 0, 1.552, 0, 0.49, 0.021, 0.49);
      for (let i = 0; i < 3; i++)
        p("#5d5b54", 0, 0.38 + i * 0.38, 0, 0.86, 0.033, 0.86);
      if (kind === "ruin") {
        const piece = p("#898674", 0.63, 0.35, 0, 0.58, 0.48, 1.0);
        piece.rotation.z = -0.16;
      }
      break;
    }
    case "crate":
    case "barrel": {
      const barrel = kind === "barrel";
      p(
        barrel ? "#725244" : "#9a7046",
        0,
        0.48,
        0,
        0.92,
        0.96,
        0.9,
        barrel ? "cylinder" : "box",
      );
      for (const y of [0.13, 0.83])
        p("#4f4e46", 0, y, 0, 0.98, 0.12, 0.97, barrel ? "cylinder" : "box");
      if (!barrel)
        for (const side of [-1, 1])
          p("#c29760", side * 0.37, 0.48, -0.46, 0.1, 0.74, 0.08);
      break;
    }
    case "growth":
    case "thorn": {
      for (let i = 0; i < 5; i++) {
        const a = (i * Math.PI * 2) / 5;
        const spike = p(
          kind === "thorn" ? "#7b453a" : "#526d3a",
          Math.sin(a) * 0.3,
          0.42 + (i % 2) * 0.2,
          Math.cos(a) * 0.3,
          0.32,
          1.1,
          0.32,
          "cone",
        );
        spike.rotation.z = Math.sin(a) * 0.5;
        spike.rotation.x = Math.cos(a) * 0.5;
      }
      break;
    }
    case "lamp": {
      p("#545b58", 0, 0.14, 0, 0.53, 0.28, 0.53);
      p("#746f57", 0, 0.83, 0, 0.14, 1.4, 0.14);
      p("#f9d989", 0, 1.55, 0, 0.38, 0.34, 0.38, "box", true);
      p("#5d6355", 0, 1.79, 0, 0.56, 0.23, 0.56, "cone");
      break;
    }
    case "bunker": {
      p("#435263", 0, 0.57, 0, 1.35, 1.14, 1.1);
      p("#788a97", 0, 1.18, 0, 1.44, 0.21, 1.25);
      p("#26393e", 0, 0.66, -0.57, 0.69, 0.6, 0.05);
      p("#a7c4cf", 0, 0.97, -0.6, 0.52, 0.1, 0.06);
      break;
    }
    case "console": {
      // Floor-bound low test vessel with the original three-panel control surface.
      const amber = Math.floor(x + z) % 3 === 1;
      p("#293345", 0, 0.08, 0, 1.45, 0.16, 1.12);
      p("#455066", 0, 0.31, 0, 1.28, 0.46, 0.96);
      p("#5a6376", 0, 0.55, 0, 1.35, 0.12, 1.04);
      p("#222a3c", 0, 0.62, 0, 1.13, 0.045, 0.83);
      p("#41465c", 0, 0.648, -0.22, 1.02, 0.04, 0.28);
      p("#252d3f", -0.2, 0.649, -0.22, 0.41, 0.04, 0.15);
      p("#171b2b", -0.28, 0.65, 0.17, 0.48, 0.04, 0.32);
      p(
        amber ? "#f2a64b" : "#47c8f0",
        -0.28,
        0.674,
        0.17,
        0.37,
        0.025,
        0.1,
        "box",
        true,
      );
      p("#1a2031", 0.31, 0.65, 0.17, 0.31, 0.04, 0.32);
      p(
        amber ? "#f5d15c" : "#d8498f",
        0.31,
        0.674,
        0.17,
        0.2,
        0.025,
        0.12,
        "box",
        true,
      );
      for (let i = 0; i < 5; i++)
        p("#5e6a79", 0, 0.13 + i * 0.077, 0.486, 0.93, 0.028, 0.025);
      break;
    }
    case "reactor": {
      p("#374d62", 0, 0.21, 0, 1.42, 0.42, 1.42, "cylinder");
      p("#2f586c", 0, 0.46, 0, 0.89, 0.42, 0.89, "cylinder");
      p("#42c9ef", 0, 0.96, 0, 0.75, 0.87, 0.75, "oct", true);
      for (let i = 0; i < 4; i++) {
        const a = (i * Math.PI) / 2;
        p(
          "#739fba",
          Math.sin(a) * 0.55,
          0.96,
          Math.cos(a) * 0.55,
          0.15,
          1.4,
          0.15,
        );
      }
      const collar = p("#4394aa", 0, 1.63, 0, 1.2, 1.2, 1.2, "ring");
      collar.rotation.x = Math.PI / 2;
      break;
    }
  }
  return group;
}
