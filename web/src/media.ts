import type { Preferences } from "./preferences";
import islandMusic from "./audio/lv1_bgm.ogg?url";
const sounds = import.meta.glob<string>(
  ["../../assets/audio/*", "!../../assets/audio/lv1_bgm.wav"],
  {
    eager: true,
    import: "default",
    query: "?url",
  },
);
const path = (name: string) =>
  name.endsWith("lv1_bgm.wav")
    ? islandMusic
    : sounds["../../assets/audio/" + name.split("/").pop()];
export class Soundtrack {
  private music = new Audio();
  private current = "";
  private steps = new Audio(path("foot_step.wav"));
  private walking = false;
  private active = new Set<HTMLAudioElement>();
  private prefs: Preferences;
  constructor(p: Preferences) {
    this.prefs = p;
    this.steps.loop = true;
    this.steps.preload = "none";
    this.music.loop = true;
    this.music.preload = "none";
  }
  adjust(p: Preferences) {
    this.prefs = p;
    this.steps.volume = p.effects / 100;
    this.music.volume = p.music / 100;
    for (const sound of this.active) sound.volume = p.effects / 100;
  }
  track(name: string) {
    if (name !== this.current) {
      this.music.pause();
      this.current = name;
      this.music.src = path(name);
    }
    this.music.volume = this.prefs.music / 100;
    if (this.music.paused && !document.hidden)
      void this.music.play().catch(() => {});
  }
  walk(active: boolean) {
    active = active && this.prefs.effects > 0 && !document.hidden;
    if (this.walking === active) return;
    this.walking = active;
    if (active)
      void this.steps.play().catch(() => {
        this.walking = false;
      });
    else {
      this.steps.pause();
      this.steps.currentTime = 0;
    }
  }
  stop() {
    this.music.pause();
    this.walk(false);
    for (const effect of this.active) effect.pause();
    this.active.clear();
  }
  effect(name: string) {
    if (!this.prefs.effects || document.hidden || this.active.size >= 12)
      return;
    const sound = new Audio(path(name));
    sound.volume = this.prefs.effects / 100;
    this.active.add(sound);
    const release = () => this.active.delete(sound);
    sound.addEventListener("ended", release, { once: true });
    sound.addEventListener("error", release, { once: true });
    void sound.play().catch(release);
  }
}
