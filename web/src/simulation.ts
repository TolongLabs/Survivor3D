import type { Level, Point } from "./types";
import { ACTOR_RADIUS, Navigation, wallIntersection } from "./navigation";

// Generated from app/config.py and attack animations by tools/export_campaign.py.
import tuning from "../generated/tuning.json";
export const WEAPON_NAMES = [
  "Revolver",
  "M1911",
  "SCAR-L",
  "AK-47",
  "RemingtonM10",
  "RPG",
  "M32GrenadeLauncher",
] as const;
export const WEAPONS = tuning.weapons;
export const ENEMY_STATS = tuning.enemies;
export type EnemyKind = keyof typeof ENEMY_STATS;
/** Yaw zero faces north (-z). Positive rotation faces east (+x). hit is seconds of invulnerability remaining. */
export interface Player extends Point {
  hp: number;
  shield: number;
  yaw: number;
  hit: number;
}
export interface Enemy extends Point {
  id: number;
  kind: EnemyKind;
  hp: number;
  yaw: number;
  hit: number;
  attack: number;
  cooldown: number;
  stuck: number;
  far: number;
}
export interface Shot extends Point {
  id: number;
  yaw: number;
  weapon: number;
  life: number;
}
export interface Effect extends Point {
  id: number;
  kind: "impact" | "explosion" | "muzzle" | "death";
  life: number;
  yaw: number;
  weapon: number;
  enemyKind?: EnemyKind;
}
export interface Input {
  moveX: number;
  moveZ: number;
  aimX: number;
  aimZ: number;
  fire: boolean;
  weapon: number;
}
export type Outcome = "playing" | "won" | "dead";
const distance = (a: Point, b: Point) => Math.hypot(a.x - b.x, a.z - b.z);
const yaw = (x: number, z: number) => Math.atan2(x, -z);
const roundTimer = (n: number) => Math.max(0, n - 1e-9);
const bodyRadius = (kind: EnemyKind) => (kind.endsWith("Orc") ? 0.34 : 0.42);

/** Earliest intersection of a projectile's entire movement segment with an actor. */
function hitTime(a: Point, b: Point, target: Enemy): number {
  const dx = b.x - a.x,
    dz = b.z - a.z,
    ox = a.x - target.x,
    oz = a.z - target.z;
  const len = dx * dx + dz * dz,
    dot = ox * dx + oz * dz,
    c = ox * ox + oz * oz - bodyRadius(target.kind) ** 2;
  if (c <= 0) return 0;
  const discriminant = dot * dot - len * c;
  if (discriminant < 0 || !len) return Infinity;
  const t = (-dot - Math.sqrt(discriminant)) / len;
  return t >= 0 && t <= 1 ? t : Infinity;
}

export class Simulation {
  readonly player: Player;
  readonly navigation: Navigation;
  enemies: Enemy[] = [];
  shots: Shot[] = [];
  effects: Effect[] = [];
  readonly emitted: Effect["kind"][] = [];
  score: number;
  remaining: number;
  outcome: Outcome = "playing";
  weapon = 1;
  private readonly available: Record<string, number>;
  private spawnTimer = tuning.enemy.spawnInterval;
  private sinceHit = Infinity;
  private nextId = 1;
  private readonly shotTimers = Array(7).fill(0) as number[];
  constructor(
    readonly level: Level,
    initialScore = 0,
    private readonly random = Math.random,
  ) {
    this.navigation = new Navigation(level.width, level.depth, level.walls);
    this.player = {
      ...this.navigation.spawnPoint(level.player),
      hp: tuning.player.hp,
      shield: tuning.player.shield,
      yaw: Math.PI,
      hit: 0,
    };
    this.navigation.update(this.player);
    this.score = initialScore;
    this.available = { ...level.limits };
    this.remaining = Object.values(this.available).reduce(
      (sum, n) => sum + n,
      0,
    );
  }
  step(dtSeconds: number, input: Input) {
    this.emitted.length = 0;
    // Substeps keep motion and collision stable regardless of browser frame pacing.
    if (
      !Number.isFinite(dtSeconds) ||
      dtSeconds <= 0 ||
      this.outcome !== "playing"
    )
      return;
    for (
      let left = dtSeconds;
      left > 1e-8 && this.outcome === "playing";
      left -= 1 / 60
    )
      this.tick(Math.min(left, 1 / 60), input);
  }
  private tick(dt: number, input: Input) {
    const player = this.player;
    this.effects = this.effects.filter((effect) => (effect.life -= dt) > 0);
    this.sinceHit += dt;
    player.hit = roundTimer(player.hit - dt);
    if (this.sinceHit >= tuning.player.shieldDelay)
      player.shield = Math.min(
        tuning.player.shield,
        player.shield + tuning.player.shieldRegen * dt,
      );
    const speed = tuning.player.speed;
    const magnitude = Math.max(1, Math.hypot(input.moveX, input.moveZ));
    this.navigation.move(
      player,
      (input.moveX / magnitude) * speed * dt,
      (input.moveZ / magnitude) * speed * dt,
      ACTOR_RADIUS,
      (next) =>
        !this.enemies.some(
          (e) =>
            e.hp > 0 &&
            distance(next, e) < ACTOR_RADIUS + bodyRadius(e.kind) &&
            distance(next, e) < distance(player, e),
        ),
    );
    this.navigation.update(player);
    if (Math.hypot(input.aimX, input.aimZ) > 1e-5)
      player.yaw = yaw(input.aimX, input.aimZ);
    if (
      Number.isInteger(input.weapon) &&
      input.weapon >= 1 &&
      input.weapon <= 7
    )
      this.weapon = input.weapon;
    this.spawnTimer -= dt;
    if (this.spawnTimer <= 1e-8) {
      this.spawnTimer += tuning.enemy.spawnInterval;
      this.spawn();
    }
    for (let i = 0; i < 7; i++)
      this.shotTimers[i] = roundTimer(this.shotTimers[i]! - dt);
    if (input.fire && this.shotTimers[this.weapon - 1] === 0) this.fire();
    this.updateShots(dt);
    for (const e of this.enemies) this.updateEnemy(e, dt);
    this.enemies = this.enemies.filter((e) => e.hp > 0);
    if (player.hp <= 0) this.outcome = "dead";
    else if (this.remaining <= 0) this.outcome = "won";
  }
  private spawn() {
    const kinds = Object.keys(this.available).filter(
      (k) => this.available[k]! > 0,
    ) as EnemyKind[];
    if (!kinds.length || !this.level.spawns.length) return;
    const pick = <T>(items: readonly T[]) =>
      items[Math.floor(this.random() * items.length)]!;
    const kind = pick(kinds),
      raw = pick(this.level.spawns);
    const pos = this.navigation.reachablePoint(raw, this.player);
    if (!pos) return;
    this.available[kind]!--;
    this.enemies.push({
      ...pos,
      id: this.nextId++,
      kind,
      hp: ENEMY_STATS[kind].hp,
      yaw: Math.PI,
      hit: 0,
      attack: 0,
      cooldown: 0,
      stuck: 0,
      far: 0,
    });
  }
  private effect(
    kind: Effect["kind"],
    pos: Point,
    life: number,
    yaw: number,
    weapon = 0,
    enemyKind?: EnemyKind,
  ) {
    this.emitted.push(kind);
    this.effects.push({
      id: this.nextId++,
      x: pos.x,
      z: pos.z,
      kind,
      life,
      yaw,
      weapon,
      enemyKind,
    });
  }
  private fire() {
    const stats = WEAPONS[this.weapon - 1]!;
    const angle = this.player.yaw;
    // Muzzle is anchored to the authored 3D actor mesh rather than the 2D sprite extent.
    const muzzle = {
      x: this.player.x + Math.sin(angle) * 0.45,
      z: this.player.z - Math.cos(angle) * 0.45,
    };
    this.effect("muzzle", muzzle, 0.08, angle, this.weapon);
    for (let pellet = 0; pellet < stats.pellets; pellet++) {
      const offset =
        stats.pellets > 1
          ? stats.spread * (pellet / (stats.pellets - 1) - 0.5)
          : 0;
      this.shots.push({
        x: this.player.x,
        z: this.player.z,
        id: this.nextId++,
        weapon: this.weapon,
        life: stats.lifetime,
        yaw: angle + offset,
      });
    }
    this.shotTimers[this.weapon - 1] = stats.cooldown;
  }
  private updateShots(dt: number) {
    const alive: Shot[] = [];
    for (const shot of this.shots) {
      const stats = WEAPONS[shot.weapon - 1]!;
      const travel = stats.speed * Math.min(dt, shot.life);
      const end = {
        x: shot.x + Math.sin(shot.yaw) * travel,
        z: shot.z - Math.cos(shot.yaw) * travel,
      };
      let hit = Infinity;
      for (const e of this.enemies) {
        if (e.hp <= 0) continue;
        const t = hitTime(shot, end, e);
        if (t < hit) {
          hit = t;
        }
      }
      let blocked = false;
      for (const wall of this.level.walls) {
        const t = wallIntersection(shot, end, wall);
        if (Number.isFinite(t) && t <= hit) {
          hit = t;
          blocked = true;
        }
      }
      shot.life = roundTimer(shot.life - dt);
      const fraction = Math.min(hit, 1);
      shot.x += (end.x - shot.x) * fraction;
      shot.z += (end.z - shot.z) * fraction;
      if (hit !== Infinity) {
        if (stats.blast) {
          this.effect("explosion", shot, 0.45, shot.yaw, shot.weapon);
          for (const e of this.enemies) {
            const d = distance(shot, e);
            if (d < stats.blast)
              this.hurtEnemy(e, stats.damage * (1 - d / stats.blast));
          }
        } else {
          this.effect("impact", shot, 0.12, shot.yaw, shot.weapon);
          // Every living actor overlapping this first contact takes damage; the shot stops here.
          for (const e of this.enemies)
            if (!blocked && distance(shot, e) <= bodyRadius(e.kind) + 1e-8)
              this.hurtEnemy(e, stats.damage);
        }
      } else if (shot.life > 0) alive.push(shot);
      else if (stats.blast)
        this.effect("explosion", shot, 0.45, shot.yaw, shot.weapon);
    }
    this.shots = alive;
  }
  private hurtEnemy(e: Enemy, damage: number) {
    if (e.hp <= 0 || e.hit > 0) return;
    e.hp = Math.max(0, e.hp - damage);
    e.hit = tuning.enemy.invulnerability;
    e.attack = 0;
    if (e.hp === 0) {
      this.score += 5000;
      this.remaining--;
      this.effect("death", e, tuning.enemy.deathDuration, e.yaw, 0, e.kind);
    }
  }
  private hurtPlayer(damage: number): boolean {
    const p = this.player;
    if (p.hit > 0 || p.hp <= 0) return false;
    const absorbed = Math.min(p.shield, damage);
    p.shield -= absorbed;
    p.hp = Math.max(0, p.hp - damage + absorbed);
    p.hit = tuning.player.invulnerability;
    this.sinceHit = 0;
    return true;
  }
  private relocate(e: Enemy) {
    const angle = this.random() * Math.PI * 2,
      r =
        tuning.enemy.relocateMin +
        this.random() * (tuning.enemy.relocateMax - tuning.enemy.relocateMin);
    const p = this.navigation.reachablePoint(
      {
        x: this.player.x + Math.cos(angle) * r,
        z: this.player.z + Math.sin(angle) * r,
      },
      this.player,
    );
    if (p) {
      e.x = p.x;
      e.z = p.z;
    }
    e.stuck = 0;
    e.far = 0;
    e.attack = 0;
  }
  private updateEnemy(e: Enemy, dt: number) {
    if (e.hp <= 0) return;
    const p = this.player,
      stats = ENEMY_STATS[e.kind],
      range = distance(e, p);
    e.cooldown = roundTimer(e.cooldown - dt);
    e.hit = roundTimer(e.hit - dt);
    e.far = range > tuning.enemy.maxDistance ? e.far + dt : 0;
    if (
      e.far >= tuning.enemy.relocateDelay ||
      e.stuck >= tuning.enemy.relocateDelay
    ) {
      this.relocate(e);
      return;
    }
    e.yaw = yaw(p.x - e.x, p.z - e.z);
    if (range <= stats.range && this.navigation.clear(e, p) && e.hit === 0) {
      e.stuck = 0;
      const previous = e.attack;
      e.attack += dt;
      // Damage occurs during the original attack animation's middle frame, not immediately on contact.
      const strike = Math.floor(stats.frames / 2) / tuning.enemy.animationSpeed;
      if (
        previous < strike + 1 / tuning.enemy.animationSpeed &&
        e.attack >= strike &&
        e.cooldown === 0 &&
        this.hurtPlayer(stats.damage)
      )
        e.cooldown = tuning.enemy.attackCooldown;
      if (e.attack >= stats.frames / tuning.enemy.animationSpeed) e.attack = 0;
      return;
    }
    e.attack = 0;
    const target = this.navigation.route(e, p);
    if (!target) {
      e.stuck += dt;
      return;
    }
    const dx = target.x - e.x,
      dz = target.z - e.z,
      len = Math.hypot(dx, dz);
    const stride = Math.min(len, stats.speed * dt);
    const before = { x: e.x, z: e.z };
    if (len > 1e-5)
      this.navigation.move(
        e,
        (dx / len) * stride,
        (dz / len) * stride,
        ACTOR_RADIUS,
      );
    e.stuck = distance(e, before) < 1e-5 ? e.stuck + dt : 0;
  }
}
