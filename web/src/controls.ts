export const defaultKeys = {
  forward: "KeyW",
  back: "KeyS",
  left: "KeyA",
  right: "KeyD",
  orbitLeft: "KeyQ",
  orbitRight: "KeyE",
  fire: "KeyF",
  pause: "Escape",
  advance: "Space",
  slot1: "Digit1",
  slot2: "Digit2",
  slot3: "Digit3",
  slot4: "Digit4",
  slot5: "Digit5",
  slot6: "Digit6",
  slot7: "Digit7",
};
export type Action = keyof typeof defaultKeys;
export const labels: Record<Action, string> = {
  forward: "Move forward",
  back: "Move backward",
  left: "Move left",
  right: "Move right",
  orbitLeft: "Orbit left",
  orbitRight: "Orbit right",
  fire: "Fire",
  pause: "Pause / resume",
  advance: "Advance dialogue",
  slot1: "Revolver",
  slot2: "M1911",
  slot3: "SCAR-L",
  slot4: "AK-47",
  slot5: "Remington M10",
  slot6: "RPG",
  slot7: "M32 grenade launcher",
};
const arrows: Record<string, Action> = {
  ArrowUp: "forward",
  ArrowDown: "back",
  ArrowLeft: "left",
  ArrowRight: "right",
};
export function actionFor(keys: Record<Action, string>, code: string) {
  return (
    (Object.keys(keys) as Action[]).find((action) => keys[action] === code) ??
    arrows[code]
  );
}
export const keyName = (code: string) =>
  code
    .replace(/^Key|^Digit/, "")
    .replace(/^Arrow/, "Arrow ")
    .replace(/(Left|Right)$/, " $1")
    .replace(/\s+/g, " ")
    .trim();
const isKey = (code: unknown): code is string =>
  typeof code === "string" &&
  /^(Key[A-Z]|Digit[0-9]|Space|Escape|Enter|Shift(Left|Right)|Arrow(Left|Right|Up|Down)|Backspace|Bracket(Left|Right)|Minus|Equal|Comma|Period|Slash|Semicolon|Quote)$/.test(
    code,
  );
const storageKey = "survivor3d.controls.v1";
export function loadKeys() {
  try {
    const keys = {
      ...defaultKeys,
      ...JSON.parse(localStorage.getItem(storageKey) ?? "{}"),
    };
    const values = Object.keys(defaultKeys).map((k) => keys[k]);
    if (values.every(isKey) && new Set(values).size === values.length)
      return Object.fromEntries(
        Object.keys(defaultKeys).map((k) => [k, keys[k]]),
      ) as Record<Action, string>;
  } catch {}
  return { ...defaultKeys };
}
export function bindControls(
  keys: Record<Action, string>,
  changed: () => void,
) {
  const root = document.getElementById("bindings")!,
    status = document.getElementById("bindingStatus")!;
  let listening: Action | null = null;
  const buttons = new Map<Action, HTMLButtonElement>();
  function refresh() {
    for (const [action, b] of buttons) {
      b.textContent =
        listening === action ? "Press a key…" : keyName(keys[action]);
      b.setAttribute("aria-label", labels[action] + ", " + b.textContent);
    }
  }
  function save() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(keys));
    } catch {}
    changed();
    refresh();
  }
  for (const action of Object.keys(defaultKeys) as Action[]) {
    const row = document.createElement("div"),
      label = document.createElement("span"),
      button = document.createElement("button");
    label.textContent = labels[action];
    button.type = "button";
    button.onclick = () => {
      listening = action;
      status.textContent = "Press a new key. Escape cancels.";
      refresh();
    };
    row.append(label, button);
    root.append(row);
    buttons.set(action, button);
  }
  document.getElementById("resetBindings")!.onclick = () => {
    Object.assign(keys, defaultKeys);
    listening = null;
    status.textContent = "Default keys restored.";
    save();
  };
  refresh();
  return {
    close() {
      listening = null;
      status.textContent = "";
      refresh();
    },
    capture(e: KeyboardEvent) {
      if (!listening) return false;
      if (e.code === "Tab") {
        listening = null;
        refresh();
        return false;
      }
      e.preventDefault();
      if (e.repeat) return true;
      if (e.code === "Escape") {
        listening = null;
        status.textContent = "Change canceled.";
        refresh();
        return true;
      }
      if (!isKey(e.code) || e.altKey || e.ctrlKey || e.metaKey) {
        status.textContent =
          "Choose a letter, number, arrow, or another game key.";
        return true;
      }
      const owner = actionFor(keys, e.code);
      if (owner && owner !== listening) {
        status.textContent =
          keyName(e.code) +
          " is assigned to " +
          labels[owner] +
          ". Choose another key.";
        return true;
      }
      keys[listening] = e.code;
      status.textContent =
        labels[listening] + " now uses " + keyName(e.code) + ".";
      listening = null;
      save();
      return true;
    },
  };
}
