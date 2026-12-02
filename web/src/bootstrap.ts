import "./style.css";
import { isMobilePlatform } from "./platform";

if (isMobilePlatform(navigator)) {
  document.getElementById("unsupported")!.hidden = false;
} else {
  await import("./main");
  document.getElementById("game")!.hidden = false;
  document.getElementById("play")?.focus({ preventScroll: true });
}
