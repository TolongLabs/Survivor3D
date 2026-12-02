export type Motion = "system" | "on" | "off";
export interface Preferences {
  sensitivity: number;
  music: number;
  effects: number;
  motion: Motion;
}
export const defaults: Preferences = {
  sensitivity: 1,
  music: 65,
  effects: 75,
  motion: "system",
};
const key = "survivor3d.preferences.v1";

function value(input: unknown, min: number, max: number, fallback: number) {
  return typeof input === "number" && Number.isFinite(input)
    ? Math.min(max, Math.max(min, input))
    : fallback;
}
export function readPreferences(
  getStorage = () => window.localStorage,
): Preferences {
  try {
    const v = JSON.parse(getStorage().getItem(key) || "{}");
    return {
      sensitivity: value(v.sensitivity, 0.4, 2, 1),
      music: value(v.music, 0, 100, 65),
      effects: value(v.effects, 0, 100, 75),
      motion: v.motion === "on" || v.motion === "off" ? v.motion : "system",
    };
  } catch {
    return { ...defaults };
  }
}
export function savePreferences(
  p: Preferences,
  getStorage = () => window.localStorage,
) {
  try {
    getStorage().setItem(key, JSON.stringify(p));
  } catch {
    /* Preferences still apply for this session. */
  }
}
