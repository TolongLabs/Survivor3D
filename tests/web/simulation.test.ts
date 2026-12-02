import { expect, test } from "bun:test";
import { Simulation, WEAPON_NAMES } from "../../web/src/simulation";
import type { Level } from "../../web/src/types";

const idle = { moveX: 0, moveZ: 0, aimX: 1, aimZ: 0, fire: false, weapon: 1 };
const tick = (sim: Simulation, seconds: number, input = idle) => {
  for (let i = 0; i < seconds * 60; i++) sim.step(1 / 60, input);
};

// Fixtures exercise ordinary inputs rather than editing game state.
const arena = {
  width: 20,
  depth: 20,
  player: { x: 3, z: 10 },
  spawns: [{ x: 10, z: 10 }],
  walls: [],
  limits: { BlueOrc: 1 },
} as unknown as Level;

test("source weapon slots remain in order", () => {
  expect(WEAPON_NAMES).toEqual([
    "Revolver",
    "M1911",
    "SCAR-L",
    "AK-47",
    "RemingtonM10",
    "RPG",
    "M32GrenadeLauncher",
  ]);
});
test("normal fire kills every spawned enemy and awards campaign score", () => {
  const sim = new Simulation(arena, 10000, () => 0);
  expect(sim.remaining).toBe(1);
  tick(sim, 3, { ...idle, fire: true, weapon: 3 });
  expect(sim.outcome).toBe("won");
  expect(sim.score).toBe(15000);
  expect(sim.remaining).toBe(0);
});
test("player speed is normalized diagonally", () => {
  const sim = new Simulation(arena, 0, () => 0);
  tick(sim, 0.4, { ...idle, moveX: 1, moveZ: 1 });
  expect(Math.hypot(sim.player.x - 3, sim.player.z - 10)).toBeCloseTo(2.5, 3);
});

test("movement cannot cross a wall and can slide along it", () => {
  const sim = new Simulation(
    { ...arena, walls: [{ x: 4, z: 0, w: 1, d: 20 }] },
    0,
    () => 0,
  );
  tick(sim, 1, { ...idle, moveX: 1, moveZ: 0.5 });
  expect(sim.player.x).toBeLessThanOrEqual(4 - 0.18);
  expect(sim.player.z).toBeGreaterThan(11);
});
test("shotgun fires five pellets with original spread", () => {
  const sim = new Simulation(arena, 0, () => 0);
  sim.step(1 / 60, { ...idle, fire: true, weapon: 5 });
  expect(sim.shots).toHaveLength(5);
  expect(sim.shots[4]!.yaw - sim.shots[0]!.yaw).toBeCloseTo(
    (15 * Math.PI) / 180,
    5,
  );
});
test("solid cover stops ordinary and explosive shots", () => {
  const level = { ...arena, walls: [{ x: 4, z: 8, w: 1, d: 4 }] };
  const regular = new Simulation(level, 0, () => 0);
  tick(regular, 0.2, { ...idle, fire: true });
  expect(regular.shots).toHaveLength(0);
  const explosive = new Simulation(level, 0, () => 0);
  tick(explosive, 0.2, { ...idle, fire: true, weapon: 6 });
  expect(explosive.shots).toHaveLength(0);
  expect(explosive.effects.some((e) => e.kind === "explosion")).toBe(true);
});
test("enemy attack consumes shield before HP, then regeneration starts after two seconds", () => {
  const sim = new Simulation(
    { ...arena, spawns: [{ x: 3, z: 8 }] },
    0,
    () => 0,
  );
  tick(sim, 1.3);
  expect(sim.player.shield).toBe(8);
  expect(sim.player.hp).toBe(100);
  tick(sim, 1.5, { ...idle, moveZ: 1 });
  expect(sim.player.shield).toBe(8);
  tick(sim, 1, { ...idle, moveZ: 1 });
  expect(sim.player.shield).toBeGreaterThan(8);
});
test("ordinary attacks can end a run in death", () => {
  const sim = new Simulation(
    { ...arena, spawns: [{ x: 3, z: 8 }] },
    0,
    () => 0,
  );
  tick(sim, 30);
  expect(sim.player.hp).toBe(0);
  expect(sim.outcome).toBe("dead");
  expect(sim.score).toBe(0);
});

import campaign from "../../web/generated/campaign.json";
import { pilot, seededRandom } from "./pilot";
const totals = [15, 30, 40, 50, 60, 85];
for (const [index, level] of campaign.levels.entries()) {
  test(`${level.name}: normal inputs clear all ${totals[index]} enemies`, () => {
    const startingScore =
      totals.slice(0, index).reduce((sum, n) => sum + n, 0) * 5000;
    const sim = new Simulation(level, startingScore, seededRandom());
    expect(sim.remaining).toBe(totals[index]);
    expect(sim.navigation.valid(sim.player)).toBe(true);
    for (
      let frame = 0;
      frame < 60 * 240 && sim.outcome === "playing";
      frame++
    ) {
      sim.step(1 / 60, pilot(sim));
      expect(sim.navigation.valid(sim.player)).toBe(true);
      for (const e of sim.enemies) expect(sim.navigation.valid(e)).toBe(true);
    }
    expect(sim.outcome).toBe("won");
    expect(sim.remaining).toBe(0);
    expect(sim.score).toBe(startingScore + totals[index]! * 5000);
  }, 30000);
}

test("one normal projectile damages overlapping enemies but stops before the enemy behind them", () => {
  const random = [0, 0, 0, 0, 0, 0.99];
  const sim = new Simulation(
    {
      ...arena,
      spawns: [
        { x: 5, z: 10 },
        { x: 10, z: 10 },
      ],
      limits: { BlueOrc: 3 },
    },
    0,
    () => random.shift() ?? 0,
  );
  tick(sim, 1.6);
  expect(sim.enemies).toHaveLength(3);
  sim.step(1 / 60, { ...idle, fire: true });
  tick(sim, 0.2);
  expect(sim.enemies.map((e) => e.hp)).toEqual([15, 15, 30]);
  expect(sim.shots).toHaveLength(0);
});

test("a player walking into a living enemy stops and can retreat", () => {
  const sim = new Simulation(
    { ...arena, spawns: [{ x: 4.5, z: 10 }] },
    0,
    () => 0,
  );
  tick(sim, 1);
  tick(sim, 0.6, { ...idle, moveX: 1 });
  expect(sim.enemies.length).toBe(1);
  const contact = sim.player.x;
  expect(contact).toBeGreaterThan(3);
  expect(contact).toBeLessThan(sim.enemies[0].x - 0.5);
  tick(sim, 0.1, { ...idle, moveX: -1 });
  expect(sim.player.x).toBeLessThan(contact);
});

test("short muzzle flashes still emit a firing cue on a slow frame", () => {
  const sim = new Simulation(arena);
  sim.step(0.1, { ...idle, fire: true });
  expect(sim.effects.some((e) => e.kind === "muzzle")).toBe(false);
  expect(sim.emitted).toEqual(["muzzle"]);
  sim.step(0.1, idle);
  expect(sim.emitted).toEqual([]);
});
