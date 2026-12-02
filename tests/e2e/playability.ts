import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  args: [
    "--no-sandbox",
    "--enable-unsafe-swiftshader",
    "--disable-dev-shm-usage",
  ],
});
const page = await browser.newPage({ viewport: { width: 1100, height: 700 } });
const errors: string[] = [];
page.on("pageerror", (e) => errors.push(e.message));
type Sample = { peak: number; time: number; plays: number; volume: number };
declare global {
  interface Window {
    mediaSamples: Record<string, Sample>;
  }
}
try {
  // Tap the game's actual media elements, preserving the output to the device.
  await page.addInitScript(() => {
    const play = HTMLMediaElement.prototype.play;
    const probes = new WeakMap<HTMLMediaElement, AnalyserNode>();
    let context: AudioContext;
    window.mediaSamples = {};
    HTMLMediaElement.prototype.play = function () {
      context ??= new AudioContext();
      void context.resume();
      let analyser = probes.get(this);
      if (!analyser) {
        analyser = context.createAnalyser();
        context.createMediaElementSource(this).connect(analyser);
        analyser.connect(context.destination);
        probes.set(this, analyser);
      }
      const samples = new Float32Array(analyser.fftSize);
      const url = this.src;
      const stats = (window.mediaSamples[url] ??= {
        peak: 0,
        time: 0,
        plays: 0,
        volume: 0,
      });
      stats.plays++;
      const sample = () => {
        analyser.getFloatTimeDomainData(samples);
        for (const s of samples) stats.peak = Math.max(stats.peak, Math.abs(s));
        stats.time = Math.max(stats.time, this.currentTime);
        stats.volume = this.volume;
      };
      const timer = setInterval(sample, 12);
      const stop = () => {
        clearInterval(timer);
        this.removeEventListener("pause", stop);
        this.removeEventListener("ended", stop);
      };
      this.addEventListener("pause", stop);
      this.addEventListener("ended", stop);
      return play.call(this).catch((error) => {
        stop();
        throw error;
      });
    };
  });
  let release!: () => void;
  const gate = new Promise<void>((resolve) => {
    release = resolve;
  });
  let pending!: () => void;
  const requested = new Promise<void>((resolve) => {
    pending = resolve;
  });
  await page.route(/frame_12(?:\.png|-[^/]+\.png)/, async (route) => {
    if (route.request().resourceType() !== "image") return route.continue();
    pending();
    await gate;
    await route.continue();
  });
  await page.goto(process.env.QA_URL || "http://127.0.0.1:4173/", {
    waitUntil: "domcontentloaded",
  });
  await page.locator("#backdrop img").waitFor();
  await Promise.race([
    requested,
    page.waitForTimeout(5000).then(() => {
      throw Error("Second title frame never requested");
    }),
  ]);
  const image = page.locator("#backdrop img");
  const first = await image.getAttribute("src");
  const clip = { x: 30, y: 30, width: 90, height: 90 };
  const painted = await page.screenshot({ clip });
  await page.waitForTimeout(900);
  assert.deepEqual(await page.screenshot({ clip }), painted);
  assert.equal(await image.getAttribute("src"), first);
  assert(
    await image.evaluate(
      (el: HTMLImageElement) => el.complete && el.naturalWidth > 0,
    ),
  );
  release();
  await page.waitForFunction(
    (src) =>
      document.querySelector("#backdrop img")?.getAttribute("src") !== src,
    first,
  );
  console.log(
    "Title held its painted frame through a delayed image request and resumed.",
  );
  const click = (id: string) => page.locator(id).click();
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const audio = async (name: string) => {
    const handle = await page.waitForFunction(
      (needle) => {
        const found = Object.entries(window.mediaSamples).find(([url]) =>
          url.includes(needle),
        )?.[1];
        return found &&
          found.peak > (needle === "lv1_bgm" ? 0.025 : 0.001) &&
          found.time > 0.02
          ? found
          : false;
      },
      name,
      { timeout: 15000 },
    );
    console.log(name, await handle.jsonValue());
  };
  await button("How to play").click();
  await click("#guideNext");
  await click("#guideNext");
  await button("Done").click();
  await audio("menu_bgm");
  await button("Controls").click();
  await button("Move forward, W").click();
  await page.keyboard.press("KeyS");
  assert.match(await page.locator("#bindingStatus").innerText(), /assigned/);
  await page.keyboard.press("KeyI");
  await click("#controlsBack");
  await page.reload();
  await button("Controls").click();
  assert(await button("Move forward, I").isVisible());
  await click("#controlsBack");
  await button("Settings").click();
  await click("#testSound");
  await audio("shoot");
  await page.locator("#effects").fill("0");
  const shotCount = () =>
    page.evaluate(
      () =>
        Object.entries(window.mediaSamples).find(([url]) =>
          url.includes("shoot"),
        )?.[1].plays ?? 0,
    );
  const prior = await shotCount();
  await click("#testSound");
  assert.equal(await shotCount(), prior);
  await page.locator("#effects").fill("75");
  await click("#back");
  await click("#play");
  await page.locator("#advance").waitFor({ timeout: 60000 });
  for (let n = 0; n < 40 && (await page.locator("#advance").isVisible()); n++)
    await page.keyboard.press("Space");
  await page.locator("#coach").waitFor();
  assert.match(await page.locator("#coach").innerText(), /Move with I/);
  await audio("lv1_bgm");
  await page.keyboard.down("KeyI");
  try {
    await page.waitForFunction(
      () =>
        document.querySelector("#coach span")?.textContent?.includes("fire"),
      undefined,
      { timeout: 15000 },
    );
    await audio("foot_step");
  } finally {
    await page.keyboard.up("KeyI");
  }
  await page.keyboard.down("KeyF");
  try {
    await page.waitForFunction(() =>
      document.querySelector("#coach span")?.textContent?.includes("weapon"),
    );
  } finally {
    await page.keyboard.up("KeyF");
  }
  assert((await shotCount()) > prior);
  await page.keyboard.press("Digit2");
  assert(await page.locator("#coach").isHidden());
  await page.keyboard.press("Escape");
  await button("Controls").click();
  await click("#resetBindings");
  assert(await button("Move forward, W").isVisible());
  await click("#controlsBack");
  await button("Resume").click();
  assert.deepEqual(errors, []);
  console.log(
    "Tutorial, remapped movement, conflict detection, persistence, restore, firing and independent effects mute passed.",
  );
} finally {
  await browser.close();
}
