---
name: game-smoke
description: Use when Survivor fails to launch, changes affect Pygame initialization or Tiled assets, or headless startup and map verification is requested.
---

# Game smoke

Work from the repository root. Read `docs/INSTALL.md` and `docs/TRD.md` for setup and resource layout.

1. Install locked dependencies with `uv sync --locked` and `bun install --frozen-lockfile` if needed.
2. Run `bun run test`. Read the complete result. It uses SDL dummy audio and video to check the title screen and first-level setup and load six bundled maps.
3. If it fails, distinguish an import, resource path, display or mixer error. Fix the smallest relevant cause, then rerun the failing check.
4. Run `bun run check` when the smoke suite is green.
5. Report commands and results. Label a real desktop playtest separately; do not infer full campaign, audible sound or hardware display coverage from a headless run.

Never enter the indefinite `Game.run()` loop in an automated smoke test. Use bounded initialization and rendering instead.
