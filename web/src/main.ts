import {
  actionFor,
  bindControls,
  keyName,
  loadKeys,
  type Action,
} from "./controls";
import data from "../generated/campaign.json";
import tuning from "../generated/tuning.json";
import type { Campaign } from "./types";
import type { World } from "./world";
import { Simulation, WEAPON_NAMES } from "./simulation";
import { readPreferences, savePreferences } from "./preferences";
import { bindSettings } from "./settings";
import { Soundtrack } from "./media";

type Phase =
  | "title"
  | "loading"
  | "dialogue"
  | "playing"
  | "paused"
  | "guide"
  | "controls"
  | "settings"
  | "dead"
  | "score"
  | "ending"
  | "error";
const campaign: Campaign = data;
const byId = <T extends HTMLElement = HTMLElement>(id: string) =>
  document.getElementById(id) as T;
const game = byId("game"),
  canvas = byId<HTMLCanvasElement>("world"),
  backdrop = byId("backdrop");
const prefs = readPreferences(),
  sound = new Soundtrack(prefs),
  osMotion = matchMedia("(prefers-reduced-motion: reduce)");
const reduced = () =>
  prefs.motion === "on" || (prefs.motion === "system" && osMotion.matches);
const apply = () => {
  game.classList.toggle("reduced", reduced());
  sound.adjust(prefs);
};
const refresh = bindSettings(prefs, () => {
  apply();
  savePreferences(prefs);
});
apply();
osMotion.addEventListener("change", apply);

const art = import.meta.glob<string>(
  "../../assets/images/backgrounds/{title_screen/frame_{0,12,24,36,48,60,72,84,96,108,120,132,144,156,168,180,192,204,216,228,240},ending_screen/frame_*}.png",
  { eager: true, import: "default", query: "?url" },
);
const frames = (folder: string) =>
  Object.entries(art)
    .filter(([path]) => path.includes("/" + folder + "/"))
    .sort(
      ([a], [b]) =>
        Number(a.match(/frame_(\d+)/)![1]) - Number(b.match(/frame_(\d+)/)![1]),
    )
    .map(([, url]) => url);
const titleFrames = frames("title_screen"),
  endingFrames = frames("ending_screen");
let phase: Phase = "title",
  origin: "title" | "paused" = "title",
  stage = 0,
  startStage = 0,
  line = 0,
  yaw = 0,
  slot = 1;
let world: World | undefined,
  sim: Simulation | undefined,
  track = "menu_bgm.mp3",
  generation = 0;
let unlock = 0,
  introUntil = 0,
  deadAt = 0,
  previous = 0,
  artIndex = -1,
  nextFrame = 0,
  lastFx = 0,
  lastHit = 0;
let firing = false,
  orbit = false,
  px = innerWidth / 2,
  py = innerHeight / 2,
  sceneDirty = true;
const held = new Set<string>();
const keys = loadKeys();
const bindingUI = bindControls(keys, () => {
  byId("advance").querySelector("small")!.textContent =
    keyName(keys.advance) + " ▸";
  byId("pause").title = "Pause (" + keyName(keys.pause) + ")";
});
byId("advance").querySelector("small")!.textContent =
  keyName(keys.advance) + " ▸";
byId("pause").title = "Pause (" + keyName(keys.pause) + ")";
let helpOrigin: "title" | "paused" | "settings" = "title",
  guideStep = 0,
  coachStep = 0,
  coachDone = false;
try {
  coachDone = localStorage.getItem("survivor3d.tutorial.completed") === "1";
} catch {}
function finishCoach() {
  coachDone = true;
  byId("coach").hidden = true;
  try {
    localStorage.setItem("survivor3d.tutorial.completed", "1");
  } catch {}
}
byId("skipCoach").onclick = finishCoach;
function coach(progress?: number) {
  if (coachDone || stage !== 0) {
    byId("coach").hidden = true;
    return;
  }
  if (progress !== undefined) {
    if (progress !== coachStep) return;
    coachStep++;
  }
  if (coachStep >= 3) {
    finishCoach();
    return;
  }
  byId("coach").hidden = false;
  byId("coach").querySelector("span")!.textContent = [
    "Move with " +
      [keys.forward, keys.left, keys.back, keys.right]
        .map(keyName)
        .join(" / ") +
      " or the arrow keys.",
    "Aim at an enemy and hold left click or " +
      keyName(keys.fire) +
      " to fire.",
    "Try another weapon with " + keyName(keys.slot2) + ".",
  ][coachStep];
}
const clearInput = () => {
  held.clear();
  firing = false;
  orbit = false;
  sound.walk(false);
};
function unlockMenuMusic() {
  if (phase === "title") sound.track("menu_bgm.mp3");
}
window.addEventListener("pointerdown", unlockMenuMusic, { capture: true });
window.addEventListener("keydown", unlockMenuMusic, { capture: true });
byId("testSound").onclick = () => sound.effect("shoot.wav");
const playTrack = (name: string) => {
  track = name;
  sound.track(name);
};
function visible(id: string, show: boolean) {
  byId(id).hidden = !show;
}
function change(next: Phase, focus?: string) {
  phase = next;
  game.dataset.phase = next;
  clearInput();
  sceneDirty = true;
  visible("title", next === "title");
  visible("loading", next === "loading");
  visible("story", next === "dialogue" || next === "ending");
  visible("hud", next === "playing");
  visible("paused", next === "paused");
  visible("result", next === "dead" || next === "score");
  visible("settings", next === "settings");
  visible("guide", next === "guide");
  visible("controls", next === "controls");
  visible("error", next === "error");
  const bg =
    next === "title" ||
    ((next === "guide" || next === "controls") &&
      (helpOrigin === "title" ||
        (helpOrigin === "settings" && origin === "title"))) ||
    (next === "settings" && origin === "title") ||
    next === "ending" ||
    next === "error";
  backdrop.hidden = !bg;
  canvas.hidden = bg || next === "loading";
  if (bg) updateBackdrop(performance.now());
  const target = focus ? byId(focus) : undefined;
  target?.focus({ preventScroll: true });
  const screen = target?.closest(".screen");
  if (screen) {
    screen.classList.remove("entering");
    void (screen as HTMLElement).offsetWidth;
    screen.classList.add("entering");
  }
  if (
    !reduced() &&
    ["playing", "dialogue", "score", "ending", "dead"].includes(next)
  ) {
    byId("veil").animate([{ opacity: 0.75 }, { opacity: 0 }], {
      duration: 180,
      easing: "ease-out",
    });
  }
  if (next === "playing") {
    unlock = performance.now() + (reduced() ? 0 : 180);
    canvas.focus({ preventScroll: true });
  }
}
const pictures = new Map<
  string,
  { image: HTMLImageElement; ready: boolean; failed: boolean }
>();
let artSequence: string[] | undefined;
function updateBackdrop(now: number) {
  const seq = phase === "ending" ? endingFrames : titleFrames;
  if (artSequence !== seq) {
    artSequence = seq;
    artIndex = -1;
    nextFrame = 0;
  }
  if (!seq.length || (reduced() && artIndex === 0) || now < nextFrame) return;
  const index = reduced() ? 0 : (artIndex + 1) % seq.length,
    url = seq[index];
  let picture = pictures.get(url);
  if (!picture) {
    const image = new Image();
    image.alt = "";
    image.src = url;
    const entry = { image, ready: false, failed: false };
    pictures.set(url, entry);
    void image.decode().then(
      () => (entry.ready = true),
      () => (entry.failed = true),
    );
    picture = entry;
  }
  if (picture.failed) {
    artIndex = index;
    nextFrame = now + 320;
    return;
  }
  if (!picture.ready) return;
  backdrop.replaceChildren(picture.image);
  artIndex = index;
  nextFrame = now + (phase === "ending" ? 340 : 320);
}
function title() {
  startStage = phase === "paused" || phase === "dead" ? stage : 0;
  ++generation;
  world?.dispose();
  world = undefined;
  sim = undefined;
  stage = 0;
  origin = "title";
  change("title", "play");
  playTrack("menu_bgm.mp3");
}
function showLine() {
  byId("line").textContent = (
    phase === "ending" ? campaign.ending : campaign.levels[stage].dialogue
  )[line];
}
async function loadStage(index: number, score: number) {
  const token = ++generation;
  stage = index;
  slot = 1;
  yaw = 0;
  line = 0;
  lastFx = 0;
  lastHit = 0;
  deadAt = 0;
  sound.stop();
  change("loading");
  const level = campaign.levels[index];
  try {
    if (!world) {
      const { World: Scene } = await import("./world");
      if (token !== generation) return;
      world = new Scene(canvas);
    }
    await world.load(level);
    if (token !== generation) return;
    sim = new Simulation({ ...level, walls: [...world.solids] }, score);
    sim.player.yaw = yaw;
    change("dialogue", "advance");
    showLine();
    world.draw(sim, yaw, 0, reduced());
    sceneDirty = false;
  } catch (err) {
    if (token !== generation) return;
    world?.dispose();
    world = undefined;
    sim = undefined;
    byId("errorText").textContent =
      "Check that WebGL 2 is enabled and the game assets are available. " +
      (err instanceof Error ? err.message : String(err));
    change("error");
    byId("error").querySelector("button")?.focus();
  }
}
function advance() {
  if (phase !== "dialogue" && phase !== "ending") return;
  sound.effect("npc_next.mp3");
  line++;
  if (
    line <
    (phase === "ending" ? campaign.ending : campaign.levels[stage].dialogue)
      .length
  ) {
    showLine();
    return;
  }
  if (phase === "ending") {
    title();
    return;
  }
  byId("stageIntro").textContent = campaign.levels[stage].name;
  introUntil = performance.now() + 2200;
  coach();
  change("playing");
  playTrack(campaign.levels[stage].music);
  updateHud();
}
function result(won: boolean) {
  byId("resultTitle").textContent = won ? "Mission complete!" : "You died!";
  byId("resultStats").textContent =
    campaign.levels[stage].name + " · Score " + sim!.score.toLocaleString();
  byId("nextStage").textContent = won ? "Continue" : "Retry";
  change(won ? "score" : "dead", "nextStage");
  if (!won) playTrack("player_death.mp3");
  else sound.effect("button_click.mp3");
}
function pause() {
  if (phase !== "playing" || sim?.outcome !== "playing") return;
  change("paused", "resume");
}
function openSettings() {
  if (phase !== "paused" && phase !== "title") return;
  origin = phase;
  sound.effect("button_click.mp3");
  if (origin === "title") playTrack("menu_bgm.mp3");
  refresh();
  change("settings", "sensitivity");
}
function back() {
  if (phase === "settings") {
    change(origin);
    byId(origin).querySelector<HTMLElement>("[data-settings]")?.focus();
  }
}
byId("play").onclick = () => {
  sound.effect("button_click.mp3");
  void loadStage(startStage, 0);
};
byId("advance").onclick = advance;
byId("pause").onclick = pause;
byId("resume").onclick = () => change("playing");
byId("back").onclick = back;
document
  .querySelectorAll<HTMLButtonElement>("[data-settings]")
  .forEach((b) => (b.onclick = openSettings));
document
  .querySelectorAll<HTMLButtonElement>("[data-title]")
  .forEach((b) => (b.onclick = title));
byId("nextStage").onclick = () => {
  if (phase === "dead") {
    void loadStage(stage, stage === 0 ? 0 : sim!.score);
    return;
  }
  if (phase !== "score") return;
  if (stage + 1 < campaign.levels.length) {
    void loadStage(stage + 1, sim!.score);
    return;
  }
  line = 0;
  change("ending", "advance");
  showLine();
  playTrack("menu_bgm.mp3");
};
function helpBack() {
  bindingUI.close();
  change(helpOrigin);
  byId(helpOrigin)
    .querySelector<HTMLElement>(
      phase === "settings" ? "[data-controls]" : lastHelp,
    )
    ?.focus();
}
let lastHelp = "[data-guide]";
function openHelp(screen: "guide" | "controls") {
  if (phase !== "title" && phase !== "settings" && phase !== "paused") return;
  helpOrigin = phase;
  lastHelp = screen === "guide" ? "[data-guide]" : "[data-controls]";
  guideStep = 0;
  showGuide();
  change(screen, screen === "guide" ? "guideNext" : "controlsBack");
}
function showGuide() {
  const steps = [
    [
      "Move and look",
      "Use " +
        [keys.forward, keys.left, keys.back, keys.right]
          .map(keyName)
          .join(" / ") +
        " or the arrow keys to move. Hold the right mouse button and drag to orbit the camera.",
    ],
    [
      "Aim and fire",
      "Point at an enemy and hold left click or " +
        keyName(keys.fire) +
        " to shoot. Solid objects stop bullets. Move around cover for a clear shot.",
    ],
    [
      "Survive the wave",
      "Switch weapons with your equipment keys (first slot: " +
        keyName(keys.slot1) +
        "). Clear every enemy to continue. Take cover to let your shield recover. Press " +
        keyName(keys.pause) +
        " to pause and change controls.",
    ],
  ];
  text("guideStep", "Field guide   " + (guideStep + 1) + " / 3");
  text("guideHeading", steps[guideStep][0]);
  text("guideCopy", steps[guideStep][1]);
  text("guideNext", guideStep === 2 ? "Done" : "Next");
}
document
  .querySelectorAll<HTMLElement>("[data-guide]")
  .forEach((b) => (b.onclick = () => openHelp("guide")));
document
  .querySelectorAll<HTMLElement>("[data-controls]")
  .forEach((b) => (b.onclick = () => openHelp("controls")));
byId("guideNext").onclick = () => {
  if (guideStep === 2) helpBack();
  else {
    guideStep++;
    showGuide();
  }
};
byId("guideBack").onclick = () => {
  if (!guideStep) helpBack();
  else {
    guideStep--;
    showGuide();
  }
};
byId("controlsBack").onclick = helpBack;
window.addEventListener("keydown", (e) => {
  if (phase === "controls" && bindingUI.capture(e)) return;
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const action = actionFor(keys, e.code);
  if (
    (action === "pause" && ["playing", "paused"].includes(phase)) ||
    (e.code === "Escape" && ["settings", "controls", "guide"].includes(phase))
  ) {
    e.preventDefault();
    if (e.repeat) return;
    if (phase === "playing") pause();
    else if (phase === "paused") change("playing");
    else if (phase === "settings") back();
    else helpBack();
    return;
  }
  if (action === "advance" && (phase === "dialogue" || phase === "ending")) {
    e.preventDefault();
    if (!e.repeat) advance();
    return;
  }
  if (phase !== "playing" || !action) return;
  e.preventDefault();
  held.add(e.code);
  if (action.startsWith("slot")) {
    slot = Number(action.slice(4));
    if (slot !== 1) coach(2);
  }
});
window.addEventListener("keyup", (e) => {
  held.delete(e.code);
});
canvas.oncontextmenu = (e) => e.preventDefault();
canvas.onpointerdown = (e) => {
  if (
    phase !== "playing" ||
    performance.now() < unlock ||
    (e.button !== 0 && e.button !== 2)
  )
    return;
  canvas.setPointerCapture(e.pointerId);
  if (e.button === 0) firing = true;
  if (e.button === 2) orbit = true;
};
window.addEventListener("pointermove", (e) => {
  if (orbit && phase === "playing")
    yaw += e.movementX * 0.006 * prefs.sensitivity;
  px = e.clientX;
  py = e.clientY;
});
window.addEventListener("pointerup", (e) => {
  if (e.button === 0) firing = false;
  if (e.button === 2) orbit = false;
});
canvas.onpointercancel = () => {
  orbit = false;
  firing = false;
};
window.addEventListener("blur", () => {
  clearInput();
  pause();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    clearInput();
    pause();
    sound.stop();
  } else if (phase !== "dialogue" && phase !== "loading") sound.track(track);
});
window.addEventListener("resize", () => (sceneDirty = true));
canvas.addEventListener("webglcontextlost", (e) => {
  e.preventDefault();
  ++generation;
  clearInput();
  sound.stop();
  byId("errorText").textContent =
    "Graphics context lost. Return to the title and try again.";
  change("error");
});
function text(id: string, value: string) {
  const node = byId(id);
  if (node.textContent !== value) node.textContent = value;
}
function updateHud() {
  if (!sim) return;
  const { hp, shield } = sim.player;
  game.classList.toggle("low-health", hp > 0 && hp <= 25);
  text("hp", String(Math.ceil(hp)));
  text("shield", String(Math.ceil(shield)));
  byId("hp").parentElement!.style.setProperty(
    "--value",
    (100 * hp) / tuning.player.hp + "%",
  );
  byId("shield").parentElement!.style.setProperty(
    "--value",
    (100 * shield) / tuning.player.shield + "%",
  );
  text("stageLabel", "Level " + (stage + 1) + " / " + sim.level.name);
  text("enemies", "Enemies " + sim.remaining);
  text("scoreLabel", "Score " + sim.score.toLocaleString());
  text(
    "weaponLabel",
    sim.weapon +
      " / 7   " +
      (sim.weapon === 5
        ? "Remington M10"
        : sim.weapon === 7
          ? "M32 Grenade Launcher"
          : WEAPON_NAMES[sim.weapon - 1]),
  );
  byId("reticle").style.left = px + "px";
  byId("reticle").style.top = py + "px";
}
function tick(now: number) {
  const dt = previous ? Math.min(0.1, Math.max(0, (now - previous) / 1000)) : 0;
  previous = now;
  if (!backdrop.hidden) updateBackdrop(now);
  if (phase === "playing" && sim && world) {
    if (now >= unlock && sim.outcome === "playing") {
      const key = (...codes: Action[]) =>
        Number([...held].some((code) => codes.includes(actionFor(keys, code))));
      yaw +=
        (key("orbitRight") - key("orbitLeft")) * dt * 2 * prefs.sensitivity;
      const right = key("right") - key("left"),
        forward = key("forward") - key("back");
      const aim = world.aim(
        sim,
        (2 * px) / innerWidth - 1,
        1 - (2 * py) / innerHeight,
      );
      const oldX = sim.player.x,
        oldZ = sim.player.z;
      sim.step(dt, {
        moveX: right * Math.cos(yaw) + forward * Math.sin(yaw),
        moveZ: right * Math.sin(yaw) - forward * Math.cos(yaw),
        aimX: aim.x,
        aimZ: aim.z,
        fire: firing || !!key("fire"),
        weapon: slot,
      });
      if (!coachDone && (oldX !== sim.player.x || oldZ !== sim.player.z))
        coach(0);
      sound.walk(
        sim.outcome === "playing" &&
          Math.hypot(sim.player.x - oldX, sim.player.z - oldZ) > 0.001,
      );
      for (const fx of sim.effects) {
        if (fx.id <= lastFx) continue;
        lastFx = fx.id;
        if (fx.kind === "muzzle") {
          sound.effect("shoot.wav");
          if (!coachDone) coach(1);
        } else if (fx.kind === "explosion") sound.effect("explosion.mp3");
        else if (fx.kind === "impact") sound.effect("impact.ogg");
      }
      if (sim.player.hit > lastHit) sound.effect("hit.mp3");
      lastHit = sim.player.hit;
    }
    world.draw(sim, yaw, dt, reduced());
    updateHud();
    byId("stageIntro").hidden = now > introUntil;
    if (sim.outcome === "won") result(true);
    else if (sim.outcome === "dead") {
      if (!deadAt) deadAt = now;
      if (now - deadAt > (reduced() ? 400 : 2000)) result(false);
    }
  } else if (sceneDirty && !canvas.hidden && sim && world) {
    world.draw(sim, yaw, 0, reduced());
    sceneDirty = false;
  }
  requestAnimationFrame(tick);
}
if (import.meta.env.MODE === "e2e") {
  // Read-only observations for Playwright. All actions still go through browser input.
  const observe = () => ({
    phase,
    stage,
    yaw,
    dialogueIndex: line,
    reducedMotion: reduced(),
    sim:
      sim &&
      structuredClone({
        level: sim.level,
        player: sim.player,
        enemies: sim.enemies,
        shots: sim.shots,
        effects: sim.effects,
        weapon: sim.weapon,
        score: sim.score,
        remaining: sim.remaining,
        outcome: sim.outcome,
      }),
  });
  Object.defineProperty(window, "survivorQA", {
    value: Object.freeze({
      observe,
      project: (x: number, z: number) => world?.project(x, z),
    }),
  });
}
change("title", "play");
requestAnimationFrame(tick);
