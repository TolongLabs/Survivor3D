import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import type { Level } from "./types";

const clamp = (n: number) => Math.max(0, Math.min(1, n));
function ramp(n: number) {
  const t = clamp(n);
  return t * t * (3 - 2 * t);
}
function shelf(
  x: number,
  z: number,
  cx: number,
  cz: number,
  w: number,
  d: number,
  bank: number,
) {
  return ramp(
    (1 - Math.max(Math.abs(x - cx) / w, Math.abs(z - cz) / d)) * bank,
  );
}

function elevation(slug: string, x: number, z: number) {
  const ripple = Math.sin(x * 0.26 + z * 0.1) * Math.cos(z * 0.23);
  switch (slug) {
    case "stranded_island": {
      const radius = Math.hypot((x - 24) / 28, (z - 18) / 29);
      return (
        -1.25 +
        3.8 * ramp((1.25 - radius) * 1.7) +
        1.9 * shelf(x, z, 23, 22, 14, 12, 3) +
        0.38 * ripple * ramp(1.5 - radius)
      );
    }
    case "overgrown_hamlet":
      return (
        0.65 * ripple +
        3.9 * shelf(x, z, 15, 9, 11, 10, 3) +
        1.9 * shelf(x, z, 33, 18, 12, 9, 3) +
        1.7 * shelf(x, z, 22, 38, 16, 8, 3)
      );
    case "cursed_wasteland": {
      const fissure = Math.min(
        Math.abs(z - (x * 0.63 + 14 + 2 * Math.sin(x * 0.25))),
        Math.abs(x - (32 + 3 * Math.sin(z * 0.3))),
      );
      return (
        0.8 * ripple +
        2.8 * ramp(fissure / 4) +
        1.4 * Math.sin(x * 0.13 - z * 0.09)
      );
    }
    case "sunken_canals": {
      const northChannel = Math.min(
        Math.abs(x - 19.4),
        Math.abs(x - 28.4),
        Math.abs(x - 41.8),
      );
      const water = Math.min(
        Math.abs(z - 12.6),
        Math.max(northChannel, z - 40, 12 - z),
      );
      return (
        -1.6 +
        2.9 * ramp((water - 0.5) / 1.75) +
        0.8 * shelf(x, z, 23.7, 25, 4, 16, 3)
      );
    }
    case "icy_vaults":
      return (
        0.6 * ripple +
        3.4 * shelf(x, z, 6, 8, 16, 18, 3) +
        2.6 * shelf(x, z, 42, 15, 12, 12, 3) +
        2 * shelf(x, z, 9, 40, 9, 9, 3) +
        1.6 * Math.cos(x * 0.11 + z * 0.06)
      );
    default:
      return (
        0.1 +
        2.1 * shelf(x, z, 24, 15, 10, 10, 3) +
        1.6 * shelf(x, z, 24, 38, 10, 8, 3) +
        1.2 * shelf(x, z, 6, 24, 6, 18, 3)
      );
  }
}

const colors: Record<string, string[]> = {
  stranded_island: ["#286476", "#4d9b9a", "#d8af71", "#8aab58", "#59784b"],
  overgrown_hamlet: ["#485c44", "#718657", "#93a36c", "#a69e80", "#c4b89a"],
  cursed_wasteland: ["#483c51", "#72434a", "#a76251", "#bd8060", "#d29a73"],
  sunken_canals: ["#29484e", "#436668", "#687467", "#96927a", "#aca68b"],
  icy_vaults: ["#5c83a0", "#80aabe", "#bad9df", "#d8e7e6", "#f0f4e9"],
  celestite_facility: ["#272c41", "#3e455b", "#505d73", "#67758a", "#8492a1"],
};

/** A one-tile triangulation shared by rendering, aiming and actor placement. */
export class Landscape {
  readonly geometry = new T.BufferGeometry();
  private heights: Float32Array;
  private stride: number;
  readonly margin = 48;
  constructor(
    readonly level: Level,
    pigment?: Uint8ClampedArray,
  ) {
    const { width, depth, slug } = level,
      m = this.margin;
    this.stride = width + 2 * m + 1;
    const rows = depth + 2 * m + 1;
    this.heights = new Float32Array(this.stride * rows);
    const positions: number[] = [],
      shades: number[] = [],
      indices: number[] = [];
    const ridges =
      slug === "cursed_wasteland"
        ? level.walls.filter(
            (w) => Math.min(w.w, w.d) < 2 && Math.max(w.w, w.d) < 9,
          )
        : [];
    const swatches = colors[slug].map((c) => new T.Color(c));
    for (let j = 0; j < rows; j++)
      for (let i = 0; i < this.stride; i++) {
        const x = i - m,
          z = j - m;
        const edge = Math.max(0, -x, x - width, -z, z - depth);
        let y0 = elevation(slug, x, z);
        if (edge === 0 && ridges.length) {
          let ridge = 0;
          for (const w of ridges) {
            const dx = Math.max(w.x - x, x - w.x - w.w, 0),
              dz = Math.max(w.z - z, z - w.z - w.d, 0);
            ridge = Math.max(ridge, 1 - ramp(Math.hypot(dx, dz) / 1.4));
          }
          y0 += ridge * 0.9;
        }
        const wave = Math.sin(x * 0.23 + z * 0.21) * Math.cos(z * 0.27);
        const basin =
          slug === "stranded_island"
            ? -1.45 + 0.08 * wave
            : slug === "celestite_facility"
              ? -3.4
              : slug === "sunken_canals"
                ? -1.68
                : -1 + 1.2 * wave;
        const y = T.MathUtils.lerp(y0, basin, ramp(edge / 5));
        this.heights[j * this.stride + i] = y;
        positions.push(x, y, z);
        const band =
          slug === "stranded_island"
            ? (y + 1.35) * 0.9
            : slug === "celestite_facility"
              ? 1.55 + y * 0.72
              : 1.3 + y * 0.68;
        const value = Math.max(0, Math.min(3.99, band + 0.16 * wave));
        const k = Math.floor(value);
        const c = swatches[k].clone().lerp(swatches[k + 1], value - k);
        const grain = Math.sin(x * 78.23 + z * 22.34) * 43758.5;
        c.multiplyScalar(0.94 + 0.1 * (grain - Math.floor(grain)));
        if (pigment && edge === 0) {
          const pixel =
            (Math.min(depth - 1, z) * width + Math.min(width - 1, x)) * 4;
          const art = new T.Color().setRGB(
            pigment[pixel] / 255,
            pigment[pixel + 1] / 255,
            pigment[pixel + 2] / 255,
            T.SRGBColorSpace,
          );
          c.lerp(art, 0.46 * ramp(Math.min(x, z, width - x, depth - z) / 3));
        }
        shades.push(c.r, c.g, c.b);
        if (i < this.stride - 1 && j < rows - 1) {
          const a = j * this.stride + i,
            b = a + 1,
            d = a + this.stride;
          indices.push(a, d, b, b, d, d + 1);
        }
      }
    this.geometry.setAttribute(
      "position",
      new T.Float32BufferAttribute(positions, 3),
    );
    this.geometry.setAttribute(
      "color",
      new T.Float32BufferAttribute(shades, 3),
    );
    const uv = [];
    for (let i = 0; i < positions.length; i += 3)
      uv.push(positions[i] / 4, positions[i + 2] / 4);
    this.geometry.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
    this.geometry.setIndex(indices);
    this.geometry.computeVertexNormals();
  }
  height(x: number, z: number) {
    const u = Math.max(
      0,
      Math.min(this.level.width + 2 * this.margin - 0.0001, x + this.margin),
    );
    const v = Math.max(
      0,
      Math.min(this.level.depth + 2 * this.margin - 0.0001, z + this.margin),
    );
    const i = Math.floor(u),
      j = Math.floor(v),
      fx = u - i,
      fz = v - j,
      a = i + j * this.stride;
    const h = this.heights,
      s = this.stride;
    return fx + fz <= 1
      ? h[a] + fx * (h[a + 1] - h[a]) + fz * (h[a + s] - h[a])
      : h[a + s + 1] +
          (1 - fz) * (h[a + 1] - h[a + s + 1]) +
          (1 - fx) * (h[a + s] - h[a + s + 1]);
  }
}

/** Build a continuous ring of silhouettes in world space for free camera orbit. */
export function horizon(land: Landscape) {
  const { width, depth, slug } = land.level,
    parts: T.BufferGeometry[] = [];
  const box = new T.BoxGeometry(),
    spire = new T.ConeGeometry(0.5, 1, 7),
    rock = new T.IcosahedronGeometry(0.5, 0),
    column = new T.CylinderGeometry(0.44, 0.5, 1, 9);
  const transform = new T.Object3D();
  function piece(
    base: T.BufferGeometry,
    c: string,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    yaw = 0,
  ) {
    const geom = base.index ? base.toNonIndexed() : base.clone();
    geom.deleteAttribute("uv");
    transform.position.set(x, y, z);
    transform.scale.set(w, h, d);
    transform.rotation.y = yaw;
    transform.updateMatrix();
    geom.applyMatrix4(transform.matrix);
    const color = new T.Color(c),
      count = geom.getAttribute("position").count,
      values = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) color.toArray(values, i * 3);
    geom.setAttribute("color", new T.BufferAttribute(values, 3));
    parts.push(geom);
  }
  for (let i = 0; i < 56; i++) {
    const a = i * 2.399963,
      r = (i % 3 === 0 ? 30 : 12) + ((i * 13) % 11);
    const dx = Math.cos(a),
      dz = Math.sin(a),
      edge = 1 / Math.max(Math.abs(dx), Math.abs(dz));
    const x = width / 2 + dx * ((width / 2) * edge + r),
      z = depth / 2 + dz * ((depth / 2) * edge + r);
    const y = land.height(x, z) - 0.6,
      h = 3 + ((i * 7) % 9);
    if (slug === "celestite_facility") {
      piece(box, "#343b56", x, y + h / 2, z, 4, h, 5, a);
      piece(box, "#5b6581", x, y + h, z, 4.6, 0.65, 5.6, a);
      piece(box, "#5bb9cd", x, y + h * 0.77, z, 4.07, 0.21, 5.07, a);
      piece(column, "#414b65", x, y + h + 1.1, z, 1.2, 2.2, 1.2);
    } else if (slug === "sunken_canals" || slug === "overgrown_hamlet") {
      const stone = slug === "sunken_canals" ? "#657875" : "#829274";
      if (slug === "overgrown_hamlet" && i % 3 !== 0) {
        piece(box, "#968774", x, y + h * 0.27, z, 4.8, h * 0.54, 4.2, a);
        piece(spire, "#606f63", x, y + h * 0.54 + 1.25, z, 7.3, 3.2, 7.1, a);
        const treeBase = land.height(x + 2.7, z + 2.7) - 0.25;
        piece(
          column,
          "#666e60",
          x + 2.7,
          treeBase + h * 0.26,
          z + 2.7,
          0.55,
          h * 0.55,
          0.55,
        );
        piece(rock, "#587757", x + 2.7, treeBase + h * 0.6, z + 2.7, 4, 3.6, 4);
        continue;
      }
      piece(box, stone, x, y + h * 0.28, z, 2, h * 0.56, 2);
      const bottom = land.height(x + 4, z) - 0.7,
        top = y + h * 0.56;
      piece(box, stone, x + 4, (bottom + top) / 2, z, 2, top - bottom, 2);
      piece(box, stone, x + 2, y + h * 0.56, z, 6.5, 1, 2.4);
      if (slug === "overgrown_hamlet")
        piece(rock, "#567651", x, y + h * 0.62, z, 5, 3.3, 5);
    } else if (slug === "icy_vaults") {
      if (i % 2 === 0) {
        piece(rock, "#809eb1", x, y + 0.5, z, 17, h, 14, a);
        piece(rock, "#cadae2", x, y + h * 0.22, z, 13, h * 0.68, 10, a);
        continue;
      }
      piece(spire, "#7192aa", x, y + h * 0.58, z, 13, h * 1.3, 11, a);
      piece(spire, "#d6e8ec", x, y + h * 0.96, z, 5.6, h * 0.56, 4.8, a);
    } else if (slug === "cursed_wasteland") {
      piece(rock, "#985c50", x, y + h * 0.32, z, 9, h * 0.9, 8, a);
      if (i % 2 === 0) continue;
      piece(column, "#955f52", x, y + h * 0.65, z, 4, h * 0.8, 4);
      piece(rock, "#c88a68", x, y + h, z, 6, 2.4, 5, a);
    } else {
      piece(rock, "#5b8282", x, y + 0.3, z, 10, h * 0.65, 8, a);
      if (i % 3 === 0) {
        piece(column, "#756752", x, y + h * 0.34, z, 0.5, h * 0.4, 0.5);
        piece(rock, "#6e915f", x, y + h * 0.56, z, 4, 1.5, 4, a);
      }
    }
  }
  const merged = mergeGeometries(parts)!;
  for (const g of [...parts, box, spire, rock, column]) g.dispose();
  return merged;
}

/** Extract broad path and soil colors without projecting painted props onto the relief. */
export function groundPigment(image: HTMLImageElement, level: Level) {
  const canvas = document.createElement("canvas");
  canvas.width = level.width;
  canvas.height = level.depth;
  const ctx = canvas.getContext("2d")!;
  ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
  return ctx.getImageData(0, 0, canvas.width, canvas.height).data;
}

/** Small repeatable material grain retains detail at the chase-camera distance. */
export function surfaceTexture(slug: string) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d")!;
  ctx.fillStyle = "#f0f0f0";
  ctx.fillRect(0, 0, 128, 128);
  let seed = 732713;
  const rand = () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const metal = slug === "celestite_facility",
    stone = slug === "sunken_canals" || slug === "overgrown_hamlet";
  for (let i = 0; i < 450; i++) {
    const tone = 204 + Math.floor(rand() * 51);
    ctx.fillStyle = "rgb(" + [tone, tone, tone].join(",") + ")";
    ctx.fillRect(
      Math.floor(rand() * 128),
      Math.floor(rand() * 128),
      1 + Math.floor(rand() * (metal ? 5 : 3)),
      1 + Math.floor(rand() * 2),
    );
  }
  if (metal || stone) {
    for (let j = 0; j < 128; j += 32) {
      ctx.fillStyle = metal ? "#989fa7" : "#bbc0b5";
      ctx.fillRect(0, j, 128, 1);
      for (let i = metal ? 0 : j % 64 ? 32 : 0; i < 128; i += 64) {
        ctx.fillRect(i, j, 1, 32);
        if (metal) {
          ctx.fillStyle = "#a2a7b1";
          ctx.fillRect(i + 3, j + 3, 2, 2);
          ctx.fillRect(i + 58, j + 26, 2, 2);
        }
      }
    }
  }
  const t = new T.CanvasTexture(canvas);
  t.colorSpace = T.SRGBColorSpace;
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.magFilter = T.NearestFilter;
  return t;
}

/** Camera-centered sky with a fixed sun direction and broken high cloud bands. */
export function skyDome(haze: string, light: string) {
  const material = new T.ShaderMaterial({
    side: T.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: {
      haze: { value: new T.Color(haze) },
      daylight: { value: new T.Color(light) },
    },
    vertexShader: `
      varying vec3 direction;
      void main(){direction=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
    `,
    fragmentShader: `
      uniform vec3 haze, daylight;
      varying vec3 direction;
      void main(){
        vec3 d=normalize(direction);
        float altitude=max(0.,d.y);
        vec3 color=mix(haze,haze*vec3(.39,.57,.80),smoothstep(0.,.54,altitude));
        vec2 p=d.xz/max(.05,d.y+.11);
        float bands=sin(p.y*3.7+sin(p.x*.8))+sin(p.y*7.3-p.x*.9)*.35+sin(p.x*2.1)*.4;
        float cloud=smoothstep(.85,1.5,bands)*smoothstep(.015,.14,altitude);
        color=mix(color,mix(haze,daylight,.6),cloud*.54);
        float sun=dot(d,normalize(vec3(-.50,.17,-.84)));
        color+=daylight*(.16*pow(max(0.,sun),85.)+.62*smoothstep(.9991,.99955,sun));
        gl_FragColor=vec4(color,1.);
        #include <colorspace_fragment>
      }
    `,
  });
  const dome = new T.Mesh(new T.SphereGeometry(84, 32, 16), material);
  dome.renderOrder = -100;
  return dome;
}
