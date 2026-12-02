import { defaults, type Preferences } from "./preferences";

export function bindSettings(p: Preferences, changed: () => void) {
  const form = document.querySelector<HTMLFormElement>(".preferences")!;
  const select = form.querySelector<HTMLSelectElement>("#motion")!;
  const sliders = (["sensitivity", "music", "effects"] as const).map((key) => ({
    key,
    control: form.querySelector<HTMLInputElement>("#" + key)!,
    value: form.querySelector<HTMLOutputElement>('output[for="' + key + '"]')!,
  }));
  function refresh() {
    for (const { key, control, value } of sliders) {
      control.value = String(p[key]);
      value.value =
        key === "sensitivity" ? p[key].toFixed(1) + "×" : p[key] + "%";
      control.style.setProperty(
        "--progress",
        (100 * (p[key] - Number(control.min))) /
          (Number(control.max) - Number(control.min)) +
          "%",
      );
    }
    select.value = p.motion;
  }
  for (const { key, control } of sliders)
    control.oninput = () => {
      p[key] = control.valueAsNumber;
      refresh();
      changed();
    };
  select.onchange = () => {
    p.motion = select.value as Preferences["motion"];
    changed();
  };
  form.onsubmit = (e) => e.preventDefault();
  form.querySelector<HTMLButtonElement>("#reset")!.onclick = () => {
    Object.assign(p, defaults);
    refresh();
    changed();
  };
  refresh();
  return refresh;
}
