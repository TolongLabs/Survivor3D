import {
  ENEMY_STATS,
  type Simulation,
  type Input,
} from "../../web/src/simulation";
import { ACTOR_RADIUS } from "../../web/src/navigation";

/** Deterministic random source for repeatable input-only campaign play. */
export function seededRandom(seed = 12345) {
  return () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}

/** Automated gameplay input, no mutation or shortcuts. Aim at the nearest living actor. */
export function pilot(sim: Simulation): Input {
  const p = sim.player;
  const threats = sim.enemies
    .map((e) => ({ e, d: Math.hypot(e.x - p.x, e.z - p.z) }))
    .sort((a, b) => a.d - b.d);
  const target = threats[0];
  if (!target)
    return { moveX: 0, moveZ: 0, aimX: 0, aimZ: -1, fire: false, weapon: 3 };
  const { e, d } = target;
  const input: Input = {
    moveX: 0,
    moveZ: 0,
    aimX: e.x - p.x,
    aimZ: e.z - p.z,
    fire: true,
    weapon: 3,
  };
  if (d > 6) return input;
  let best = -Infinity;
  for (let i = 0; i < 8; i++) {
    const angle = (i * Math.PI) / 4,
      dx = Math.sin(angle),
      dz = Math.cos(angle);
    const next = { x: p.x + dx * 2, z: p.z + dz * 2 };
    if (!sim.navigation.clear(p, next, ACTOR_RADIUS)) continue;
    const safety = threats.reduce(
      (min, t) =>
        Math.min(
          min,
          Math.hypot(next.x - t.e.x, next.z - t.e.z) -
            ENEMY_STATS[t.e.kind].range,
        ),
      Infinity,
    );
    const far = { x: p.x + dx * 4, z: p.z + dz * 4 };
    const score =
      safety + (sim.navigation.clear(p, far, ACTOR_RADIUS) ? 0.65 : 0);
    if (score > best) {
      best = score;
      input.moveX = dx;
      input.moveZ = dz;
    }
  }
  return input;
}
