/**
 * Real-input desktop Chromium campaign playthrough.
 * Start the dev/preview server with the QA observer enabled, then
 * QA_URL=http://127.0.0.1:4173/?qa=1 bun tests/e2e/campaign.ts
 */
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { chromium, devices, type Page } from "playwright-core";
import { Navigation, ACTOR_RADIUS } from "../../web/src/navigation";
import type { Simulation, Input } from "../../web/src/simulation";
import { pilot } from "../web/pilot";
import campaign from "../../web/generated/campaign.json";

type Snapshot = {
  phase: string;
  stage: number;
  sim: Omit<Simulation, "navigation" | "step"> | null;
  yaw: number;
  dialogueIndex: number;
  reducedMotion: boolean;
};

type QAWindow = Window & {
  survivorQA: {
    observe(): Snapshot;
    project(x: number, z: number): { x: number; y: number };
  };
};

const url = process.env.QA_URL ?? "http://127.0.0.1:4173/?qa=1";
const directory = resolve(process.env.QA_DIR ?? ".git/campaign-qa");
const viewport = { width: 1366, height: 768 };
const errors: string[] = [];
const report = {
  url,
  viewport,
  renderer: "",
  frameTimesMs: { p50: 0, p95: 0 },
  gameplayFrameTimesMs: { p50: 0, p95: 0 },
  facilityFrameTimesMs: { p50: 0, p95: 0 },
  settingsPersistence: false,
  paused: false,
  retry: false,
  selectedWeapons: [] as number[],
  firedWeapons: [] as number[],
  pauseSettingsBack: false,
  ending: false,
  levels: [] as {
    stage: number;
    slug: string;
    screenshot: string;
    score: number;
    hp: number;
    attempts: number;
    elapsedSeconds: number;
  }[],
  errors,
};
const virtualClock = process.env.QA_REALTIME !== "1";
let clockPaused = false;
async function wait(page: Page, ms: number) {
  if (!clockPaused) return page.waitForTimeout(ms);
  if (process.env.QA_FULL_RAF === "1") return page.clock.runFor(ms);
  // Advance ordinary RAF callbacks at a 10 FPS browser cadence. The game
  // clamps frame dt to 100 ms and internally performs 60 Hz physics substeps.
  // This keeps real browser input/physics while avoiding redundant software
  // WebGL draws in automated runs without a physical GPU.
  for (let left = ms; left > 0; left -= 100)
    await page.clock.fastForward(Math.min(left, 100));
}
const observe = (page: Page) =>
  page.evaluate(() => (window as unknown as QAWindow).survivorQA.observe());
const project = (page: Page, x: number, z: number) =>
  page.evaluate(
    ({ x, z }) => (window as unknown as QAWindow).survivorQA.project(x, z),
    { x, z },
  );
const wrap = (angle: number) => Math.atan2(Math.sin(angle), Math.cos(angle));
const inView = (p: { x: number; y: number }) =>
  p.x > 36 &&
  p.x < viewport.width - 36 &&
  p.y > 72 &&
  p.y < viewport.height - 72;

async function waitPhase(page: Page, phase: string, maxMs = 10000) {
  for (let ms = 0; ms < maxMs; ms += 125) {
    if ((await observe(page)).phase === phase) return;
    await wait(page, 125);
  }
  throw new Error(`Expected ${phase}, got ${(await observe(page)).phase}`);
}

async function click(page: Page, name: string) {
  // Locators still dispatch trusted input with the page's animation clock paused.
  await page.getByRole("button", { name, exact: true }).click({ force: true });
  await wait(page, 100);
}

async function dialogue(page: Page, phase: "dialogue" | "ending") {
  await waitPhase(page, phase);
  const initial = await observe(page);
  const lines =
    phase === "ending"
      ? campaign.ending
      : campaign.levels[initial.stage]!.dialogue;
  for (let n = 0; n < lines.length; n++) {
    const state = await observe(page);
    assert.equal(state.phase, phase);
    assert.equal(state.dialogueIndex, n);
    assert.equal(await page.locator("#line").textContent(), lines[n]);
    await page.keyboard.press("Space");
    await wait(page, 250);
  }
  assert.notEqual((await observe(page)).phase, phase, `Stuck in ${phase}`);
}

class Controller {
  private held = new Set<string>();
  private firing = false;
  private navigation: Navigation;
  constructor(
    private page: Page,
    level: Simulation["level"],
  ) {
    this.navigation = new Navigation(level.width, level.depth, level.walls);
  }
  async release() {
    for (const key of this.held) await this.page.keyboard.up(key);
    this.held.clear();
    if (this.firing) await this.page.mouse.up();
    this.firing = false;
  }
  private async keys(keys: Set<string>) {
    for (const key of this.held)
      if (!keys.has(key)) await this.page.keyboard.up(key);
    for (const key of keys)
      if (!this.held.has(key)) await this.page.keyboard.down(key);
    this.held = keys;
  }
  private async fire(yes: boolean) {
    if (yes === this.firing) return;
    this.firing = yes;
    if (yes) await this.page.mouse.down();
    else await this.page.mouse.up();
  }
  private async turn(delta: number) {
    await this.fire(false);
    // Keep drags near screen center and away from the HUD.
    const dx = Math.max(-500, Math.min(500, delta / 0.006));
    await this.page.mouse.move(viewport.width / 2, viewport.height / 2);
    await this.page.mouse.down({ button: "right" });
    await this.page.mouse.move(viewport.width / 2 + dx, viewport.height / 2);
    await this.page.mouse.up({ button: "right" });
  }
  private moveKeys(
    input: Input,
    sim: NonNullable<Snapshot["sim"]>,
    yaw: number,
  ) {
    if (!input.moveX && !input.moveZ) return new Set<string>();
    let best = 0.1;
    let keys = new Set<string>();
    // The renderer's camera yaw is measured heading north at zero.
    for (const [right, forward, names] of [
      [0, 1, ["w"]],
      [1, 1, ["w", "d"]],
      [1, 0, ["d"]],
      [1, -1, ["s", "d"]],
      [0, -1, ["s"]],
      [-1, -1, ["s", "a"]],
      [-1, 0, ["a"]],
      [-1, 1, ["w", "a"]],
    ] as const) {
      const x =
        (Math.cos(yaw) * right + Math.sin(yaw) * forward) /
        Math.hypot(right, forward);
      const z =
        (Math.sin(yaw) * right - Math.cos(yaw) * forward) /
        Math.hypot(right, forward);
      const p = sim.player;
      if (
        !this.navigation.clear(
          p,
          { x: p.x + 1.5 * x, z: p.z + 1.5 * z },
          ACTOR_RADIUS,
        )
      )
        continue;
      const score = x * input.moveX + z * input.moveZ;
      if (score > best) {
        best = score;
        keys = new Set(names);
      }
    }
    return keys;
  }
  async drive(snapshot: Snapshot) {
    const sim = snapshot.sim!;
    const input = pilot({ ...sim, navigation: this.navigation } as Simulation);
    const p = sim.player;
    let yaw = snapshot.yaw;
    // Use a short projected vector to aim even if the actual enemy is far away.
    if (input.fire) {
      const target = Math.atan2(input.aimX, -input.aimZ);
      const magnitude = Math.hypot(input.aimX, input.aimZ);
      const range = Math.max(2, Math.min(magnitude, 10));
      const aim = {
        x: p.x + (input.aimX / magnitude) * 3,
        z: p.z + (input.aimZ / magnitude) * 3,
      };
      let mouse = await project(
        this.page,
        p.x + (input.aimX / magnitude) * range,
        p.z + (input.aimZ / magnitude) * range,
      );
      if (!inView(mouse)) mouse = await project(this.page, aim.x, aim.z);
      if (!inView(mouse)) {
        await this.keys(new Set());
        await this.turn(wrap(target - yaw));
        // One real simulation update allows camera transforms to settle.
        await wait(this.page, 32);
        const current = await observe(this.page);
        yaw = current.yaw;
        mouse = await project(this.page, aim.x, aim.z);
      }
      if (inView(mouse)) {
        await this.page.mouse.move(mouse.x, mouse.y);
        await this.fire(true);
      } else await this.fire(false);
    } else await this.fire(false);
    await this.keys(this.moveKeys(input, sim, yaw));
  }
}

async function telemetry(page: Page, gameplay = false) {
  const result = await page.evaluate(async () => {
    const canvas = document.createElement("canvas");
    const gl = canvas.getContext("webgl2");
    const info = gl?.getExtension("WEBGL_debug_renderer_info");
    const renderer = gl
      ? String(gl.getParameter(info?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER))
      : "WebGL2 unavailable";
    const ticks: number[] = [];
    let last = performance.now();
    await new Promise<void>((done) => {
      const frame = (now: number) => {
        ticks.push(now - last);
        last = now;
        if (ticks.length < 45) requestAnimationFrame(frame);
        else done();
      };
      requestAnimationFrame(frame);
    });
    ticks.shift();
    ticks.sort((a, b) => a - b);
    return {
      renderer,
      p50: ticks[Math.floor(ticks.length * 0.5)]!,
      p95: ticks[Math.floor(ticks.length * 0.95)]!,
    };
  });
  report.renderer = result.renderer;
  const times = { p50: result.p50, p95: result.p95 };
  if (gameplay) report.gameplayFrameTimesMs = times;
  else report.frameTimesMs = times;
}

async function verifyMenus(page: Page) {
  await click(page, "Settings");
  await waitPhase(page, "settings");
  const toggle = page.getByLabel(/reduced motion/i);
  await toggle.focus();
  await page.keyboard.press("Home");
  // The native select has system / on / off in that order.
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  assert.equal(await toggle.inputValue(), "on");
  const music = page.getByRole("slider", { name: /^Music\b/i });
  await music.focus();
  await page.keyboard.press("Home");
  for (let i = 0; i < 40; i++) await page.keyboard.press("ArrowRight");
  assert.equal(await music.inputValue(), "40");
  const sensitivity = page.getByRole("slider", { name: /camera sensitivity/i });
  await sensitivity.focus();
  await page.keyboard.press("Home");
  for (let i = 0; i < 9; i++) await page.keyboard.press("ArrowRight");
  assert.equal(await sensitivity.inputValue(), "1.3");
  const effects = page.getByRole("slider", { name: /sound effects/i });
  await effects.focus();
  await page.keyboard.press("Home");
  for (let i = 0; i < 25; i++) await page.keyboard.press("ArrowRight");
  assert.equal(await effects.inputValue(), "25");
  await page.screenshot({ path: resolve(directory, "settings.png") });
  await click(page, "Back");
  await waitPhase(page, "title");
  // Reload verifies settings persistence, not simply persistence across panels.
  await page.reload({ waitUntil: "networkidle" });
  await waitPhase(page, "title");
  await click(page, "Settings");
  await waitPhase(page, "settings");
  assert.equal(await toggle.inputValue(), "on");
  assert.equal(await music.inputValue(), "40");
  assert.equal((await observe(page)).reducedMotion, true);
  assert.equal(await sensitivity.inputValue(), "1.3");
  assert.equal(await effects.inputValue(), "25");
  report.settingsPersistence = true;
  console.log("Settings persistence verified");
  // Restore the documented base sensitivity used by the drag controller.
  await sensitivity.focus();
  for (let i = 0; i < 3; i++) await page.keyboard.press("ArrowLeft");
  assert.equal(await sensitivity.inputValue(), "1");

  await click(page, "Back");
  await waitPhase(page, "title");
}

async function play(page: Page) {
  await page.goto(url, { waitUntil: "networkidle" });
  await page.waitForFunction(
    () => !!(window as unknown as QAWindow).survivorQA,
  );
  await telemetry(page);
  await verifyMenus(page);
  await click(page, "Play");
  await dialogue(page, "dialogue");
  await waitPhase(page, "playing");
  await telemetry(page, true);
  await page.evaluate(() => {
    const nativeFrame = window.requestAnimationFrame.bind(window);
    Object.defineProperty(window, "qaNativeFrameSample", {
      value: () =>
        new Promise<number[]>((done) => {
          const times: number[] = [];
          function sample(t: number) {
            times.push(t);
            if (times.length < 25) nativeFrame(sample);
            else done(times);
          }
          nativeFrame(sample);
        }),
    });
  });
  if (virtualClock) {
    const start = new Date();
    await page.clock.install({ time: start });
    await page.clock.pauseAt(new Date(start.getTime() + 1000));
    clockPaused = true;
  }
  await page.keyboard.press("Escape");
  await waitPhase(page, "paused");
  const paused = await observe(page);
  await wait(page, 500);
  assert.deepEqual((await observe(page)).sim, paused.sim);
  await click(page, "Settings");
  await waitPhase(page, "settings");
  await click(page, "Back");
  await waitPhase(page, "paused");
  const afterSettings = await observe(page);
  assert.deepEqual(afterSettings.sim, paused.sim);
  assert.equal(afterSettings.yaw, paused.yaw);
  report.pauseSettingsBack = true;
  report.paused = true;
  console.log(
    "Pause verified; gameplay frame times",
    report.gameplayFrameTimesMs,
  );
  await click(page, "Resume");
  await waitPhase(page, "playing");

  for (let weapon = 1; weapon <= 7; weapon++) {
    await page.keyboard.press(String(weapon));
    await wait(page, 100);
    const selected = (await observe(page)).sim!;
    assert.equal(selected.weapon, weapon);
    report.selectedWeapons.push(weapon);
    const priorIds = new Set(
      [...selected.shots, ...selected.effects].map((item) => item.id),
    );
    await page.mouse.move(viewport.width / 2, viewport.height / 2);
    await page.mouse.down();
    await wait(page, 50);
    const fired = (await observe(page)).sim!;
    await page.mouse.up();
    assert.ok(
      fired.shots.some(
        (shot) => shot.weapon === weapon && !priorIds.has(shot.id),
      ) ||
        fired.effects.some(
          (effect) =>
            effect.kind === "muzzle" &&
            effect.weapon === weapon &&
            !priorIds.has(effect.id),
        ),
      `Weapon slot ${weapon} did not fire from trusted mouse input`,
    );
    report.firedWeapons.push(weapon);
  }
  // Deliberately allow a legitimate defeat, then exercise Retry once.
  for (
    let ms = 0;
    ms < 180000 && (await observe(page)).phase === "playing";
    ms += 250
  )
    await wait(page, 250);
  await waitPhase(page, "dead");
  await click(page, "Retry");
  if ((await observe(page)).phase !== "playing")
    await dialogue(page, "dialogue");
  await waitPhase(page, "playing");
  assert.equal((await observe(page)).sim?.player.hp, 100);
  report.retry = true;
  console.log("Natural defeat, all weapon selections and retry verified");

  for (let stage = 0; stage < 6; stage++) {
    let attempts = 0;
    let elapsed = 0;
    let screenshot = "";
    let expectedStartScore = stage ? report.levels[stage - 1]!.score : 0;
    for (;;) {
      attempts++;
      const start = await observe(page);
      assert.equal(start.stage, stage);
      assert.equal(start.sim?.score, expectedStartScore);
      const expectedScore =
        expectedStartScore +
        Object.values(start.sim!.level.limits).reduce((a, b) => a + b, 0) *
          5000;
      const controller = new Controller(page, start.sim!.level);
      await page.keyboard.press("3");
      for (let ms = 0; ms < 240000; ms += 100) {
        const state = await observe(page);
        if (state.phase !== "playing") break;
        await controller.drive(state);
        await wait(page, 100);
        elapsed += 0.1;
        if (stage === 5 && !report.facilityFrameTimesMs.p50 && ms >= 8000) {
          await controller.release();
          if (virtualClock) await page.clock.resume();
          const frames = await page.evaluate(() =>
            (
              window as unknown as {
                qaNativeFrameSample: () => Promise<number[]>;
              }
            ).qaNativeFrameSample(),
          );
          if (virtualClock) {
            const now = await page.evaluate(() => Date.now());
            await page.clock.pauseAt(new Date(now + 300));
          }
          const deltas = frames
            .slice(1)
            .map((value, index) => value - frames[index]!)
            .sort((a, b) => a - b);
          report.facilityFrameTimesMs = {
            p50: deltas[Math.floor(deltas.length * 0.5)]!,
            p95: deltas[Math.floor(deltas.length * 0.95)]!,
          };
          console.log("Facility real frame times", report.facilityFrameTimesMs);
        }
        if (!screenshot && ms >= 2500) {
          screenshot = `${stage + 1}-${start.sim!.level.slug}.png`;
          await page.screenshot({ path: resolve(directory, screenshot) });
        }
        if (ms % 10000 === 0)
          console.log(
            `Stage ${stage + 1}, ${ms / 1000}s: remaining ${state.sim?.remaining}, HP ${state.sim?.player.hp}`,
          );
      }
      await controller.release();
      const end = await observe(page);
      if (end.phase === "score" || end.phase === "ending") {
        assert.equal(end.sim?.remaining, 0);
        assert.equal(end.sim?.score, expectedScore);
        report.levels.push({
          stage,
          slug: start.sim!.level.slug,
          screenshot,
          score: end.sim!.score,
          hp: end.sim!.player.hp,
          attempts,
          elapsedSeconds: elapsed,
        });
        await writeFile(
          resolve(directory, "report.json"),
          JSON.stringify(report, null, 2),
        );
        console.log(
          `Cleared ${start.sim!.level.name}: ${end.sim!.score} points`,
        );
        break;
      }
      assert.equal(end.phase, "dead", `Stage ${stage + 1} did not finish`);
      assert.ok(attempts < 3, `Stage ${stage + 1} defeated three times`);
      expectedStartScore = stage ? end.sim!.score : 0;
      await click(page, "Retry");
      if ((await observe(page)).phase !== "playing")
        await dialogue(page, "dialogue");
      await waitPhase(page, "playing");
    }
    if ((await observe(page)).phase === "score") await click(page, "Continue");
    if (stage < 5) {
      await dialogue(page, "dialogue");
      await waitPhase(page, "playing");
    }
  }
  await dialogue(page, "ending");
  await waitPhase(page, "title");
  report.ending = true;
  assert.equal(errors.length, 0, errors.join("\n"));
}

await mkdir(directory, { recursive: true });
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  headless: true,
  args: [
    "--no-sandbox",
    "--enable-unsafe-swiftshader",
    "--disable-dev-shm-usage",
  ],
});
const page = await browser.newPage({ viewport });
page.on("pageerror", (error) => errors.push(error.message));
page.on("console", (message) => {
  if (message.type() === "error") errors.push(message.text());
});
page.on("requestfailed", (request) => {
  const message = request.failure()?.errorText;
  if (message !== "net::ERR_ABORTED")
    errors.push(`${message}: ${request.url()}`);
});
page.on("response", (response) => {
  if (response.status() >= 400)
    errors.push(`HTTP ${response.status()}: ${response.url()}`);
});
try {
  const mobile = await browser.newContext(devices["Pixel 7"]);
  try {
    const phone = await mobile.newPage();
    const gameRequests: string[] = [];
    phone.on("request", (request) => {
      if (
        /\/(src\/main\.ts|main-[^/]*\.js|world-[^/]*\.js|media\/)/.test(
          new URL(request.url()).pathname,
        )
      )
        gameRequests.push(request.url());
    });
    await phone.goto(url, { waitUntil: "networkidle" });
    await phone.getByRole("heading", { name: "Desktop required" }).waitFor();
    assert.equal(
      await phone.getByRole("button", { name: "Play", exact: true }).count(),
      0,
    );
    assert.deepEqual(gameRequests, []);
  } finally {
    await mobile.close();
  }
  await play(page);
} catch (error) {
  errors.push(String(error));
  await page
    .screenshot({ path: resolve(directory, "failure.png") })
    .catch(() => {});
  throw error;
} finally {
  await writeFile(
    resolve(directory, "report.json"),
    JSON.stringify(report, null, 2),
  );
  await browser.close();
}
