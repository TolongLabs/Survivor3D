# Conventions

## Python

- Match the surrounding module structure and keep changes narrowly scoped.
- Use `config.py` for numeric settings and `constant.py` for labels, resource paths and map metadata.
- Keep gameplay behavior stable for maintenance-only changes.
- Add focused checks for changed behavior. Avoid mass reformatting the existing game source.

## Browser edition

- Keep simulation and navigation independent of the Three.js renderer and browser input.
- Use tile-space coordinates consistently; canonical map and encounter data come from the Python source.
- Write focused simulation tests and exercise changed interactions in the browser.

## Assets

Preserve original resources and attribution. Use exact case-sensitive names; check both TMX and TSX references when editing a map. Keep generated documentation artwork separate from game assets.

## Tooling and docs

uv owns Python dependencies and `uv.lock`. Bun owns browser dependencies, development scripts and `bun.lock`. Update committed locks with manifest changes. Keep top-level project documents in uppercase filenames under `docs/`; detailed references belong in purpose-specific subdirectories.

See the [tooling decision](decisions/0001-locked-desktop-workspace.md), [Markdown style](agents/markdown-style.md) and [contributing guide](../CONTRIBUTING.md).
