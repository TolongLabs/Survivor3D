import { expect, test } from "bun:test";
import {
  defaults,
  readPreferences,
  savePreferences,
} from "../../web/src/preferences";

function store(initial: string | null = null) {
  let value = initial;
  return () =>
    ({
      getItem: () => value,
      setItem: (_key: string, text: string) => {
        value = text;
      },
    }) as Storage;
}
test("preferences survive a new read and keep the system motion setting", () => {
  const local = store();
  savePreferences({ ...defaults, music: 0, sensitivity: 1.7 }, local);
  expect(readPreferences(local)).toEqual({
    ...defaults,
    music: 0,
    sensitivity: 1.7,
  });
});
test("invalid or blocked storage keeps the game playable", () => {
  const blocked = () => {
    throw new Error("storage unavailable");
  };
  expect(readPreferences(blocked)).toEqual(defaults);
  expect(() => savePreferences(defaults, blocked)).not.toThrow();
  for (const raw of ["{", "null", "[]", "3"]) {
    expect(readPreferences(store(raw))).toEqual(defaults);
  }
  expect(
    readPreferences(
      store('{"music":999,"effects":-20,"motion":"bad","sensitivity":"fast"}'),
    ),
  ).toEqual({ ...defaults, music: 100, effects: 0 });
});
