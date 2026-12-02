<a id="readme-top"></a>

<!-- PROJECT BANNER -->

<br />
<div align="center">
  <a href="https://github.com/TolongLabs/Survivor3D">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.webp" />
      <img src="docs/images/banner-light.webp" alt="Survivor3D wordmark over pixel-art ruins, icy mountains and a mysterious teal-lit facility" width="100%" />
    </picture>
  </a>

  <h1>Survivor3D</h1>

  <p>
    A story-driven 3D pixel-art survival shooter across six worlds shaped by NexPrime.
    <br />
    <a href="#quick-setup"><strong>Quick Setup &rarr;</strong></a>
    &middot;
    <a href="https://survivor3d-three.vercel.app/">Play in your browser</a>
    &middot;
    <a href="#screenshots">Screenshots</a>
    &middot;
    <a href="#documentation">Documentation</a>
    &middot;
    <a href="https://github.com/TolongLabs/Survivor3D/issues/new/choose">Report A Bug</a>
    <br />
  </p>

[![CI][ci-badge]][ci-url]
[![Licence][licence-badge]][licence-url]
[![Python][python-badge]][python-url]
[![Three.js](https://img.shields.io/badge/Three.js-WebGL-282b45?style=for-the-badge)](https://threejs.org/)
[![uv][uv-badge]][uv-url]
[![Bun][bun-badge]][bun-url]
[![Ruff][ruff-badge]][ruff-url]

</div>

<!-- TABLE OF CONTENTS -->

## Table Of Contents

<details>
  <summary>Expand</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#links">Links</a></li>
        <li><a href="#a-journey-with-veyra">A Journey With Veyra</a></li>
        <li><a href="#screenshots">Screenshots</a></li>
        <li><a href="#how-a-run-works">How A Run Works</a></li>
        <li><a href="#features">Features</a></li>
        <li><a href="#architecture">Architecture</a></li>
        <li><a href="#project-structure">Project Structure</a></li>
        <li><a href="#tech-stack">Tech Stack</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#quick-setup">Quick Setup</a></li>
        <li><a href="#play-the-game">Play The Game</a></li>
        <li><a href="#work-on-the-game">Work On The Game (Development)</a></li>
        <li><a href="#run-tests">Run Tests</a></li>
      </ul>
    </li>
    <li><a href="#operations">Operations</a></li>
    <li><a href="#rules-across-modules">Rules Across Modules</a></li>
    <li><a href="#engineering-highlights">Engineering Highlights</a></li>
    <li><a href="#documentation">Documentation</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#maintainers">Maintainers</a></li>
    <li><a href="#ai-disclosure">AI Disclosure</a></li>
    <li><a href="#licence">Licence</a></li>
    <li><a href="#acknowledgements">Acknowledgements</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->

<a id="about-the-project"></a>

## About The Project

Survivor3D is a third-person fork of Survivor. Follow Veyra through six worlds shaped by NexPrime. Orbit the elevated chase camera to aim across causeways, climb the island terraces and fight your way to the heart of Celestite Facility.

Play on a desktop or laptop with a keyboard and mouse. Phones and tablets show a desktop-required screen. The campaign can also run from a local server. [Play Survivor3D](https://survivor3d-three.vercel.app/).

<a id="links"></a>

### Links

| Resource               | Link                                                                 |
| ---------------------- | -------------------------------------------------------------------- |
| Project Brief          | [`docs/BRIEF.md`](docs/BRIEF.md), scope and history                  |
| Product Requirements   | [`docs/PRD.md`](docs/PRD.md), existing game behaviour                |
| Technical Requirements | [`docs/TRD.md`](docs/TRD.md), module contracts and checks            |
| Decision Records       | [`docs/decisions/`](docs/decisions/README.md), engineering decisions |
| Installation           | [`docs/INSTALL.md`](docs/INSTALL.md), setup and troubleshooting      |
| Releases               | [GitHub Releases](https://github.com/TolongLabs/Survivor3D/releases) |

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="a-journey-with-veyra"></a>

### A Journey With Veyra

Veyra awakens the survivor and reveals what happened to the world. Dialogue introduces each new environment before the player takes control.

<a id="screenshots"></a>

### Screenshots

Select a gameplay frame to open it at full size. The six frames follow the campaign in play order.

| Stranded Island                                                                                                              | Overgrown Hamlet                                                                                                                |
| ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| [![Survivor on the wooded island terrace](docs/images/campaign-3d.webp)](docs/images/campaign-3d.webp)                       | [![Survivor on the raised temple grounds](docs/images/overgrown-hamlet.webp)](docs/images/overgrown-hamlet.webp)                |
| **Cursed Wasteland**                                                                                                         | **Sunken Canals**                                                                                                               |
| [![Ochre ridges and rock formations of the wasteland](docs/images/cursed-wasteland.webp)](docs/images/cursed-wasteland.webp) | [![The survivor above the sunken channels](docs/images/sunken-canals.webp)](docs/images/sunken-canals.webp)                     |
| **Icy Vaults**                                                                                                               | **Celestite Facility**                                                                                                          |
| [![The glacier terraces of Icy Vaults](docs/images/icy-vaults.webp)](docs/images/icy-vaults.webp)                            | [![Elevated reactor decks inside Celestite Facility](docs/images/celestite-facility.webp)](docs/images/celestite-facility.webp) |

**Beyond the arena** · From the map boundary, the chase camera looks over offshore islets, hilltop houses, sandstone mesas, flooded aqueducts, glaciers and the facility skyline. The views below follow the same campaign order.

[![Six views looking outward from the playable maps](docs/images/horizons.webp)](docs/images/horizons.webp)

**Equipment** · The seven equipped models, rendered close up in slot order.

![Revolver, M1911, SCAR-L, AK-47, Remington M10, RPG and M32 grenade launcher](docs/images/equipment.webp)

<a id="how-a-run-works"></a>

### How A Run Works

1. **Receive.** Read keyboard movement, mouse aim and actions.
2. **Update.** The active game advances its screen and updates its simulation.
3. **Draw.** The camera renders the world; the UI draws status and effects.
4. **Progress.** Finish the current level to move to the next one, or retry after defeat.

[`docs/TRD.md`](docs/TRD.md) explains the boundaries and game loop.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="features"></a>

### Features

| Feature                          | What The Player Gets                                                                                  |
| -------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Six Worlds**                   | Stranded Island, Overgrown Hamlet, Cursed Wasteland, Sunken Canals, Icy Vaults and Celestite Facility |
| **Story Progression**            | Veyra's dialogue, level introductions and an ending scene                                             |
| **Survival Gameplay**            | Waves of enemies, a score system and increasingly challenging maps                                    |
| **Seven In-Game Weapon Choices** | Distinct fictional gameplay patterns selectable during a run                                          |
| **Health And Shield**            | Health bars, shield recovery and visual feedback                                                      |
| **Pixel-Art Presentation**       | Animated characters, sculpted landscapes, an elevated chase camera and a pixel-art HUD                |
| **Browser Settings**             | Camera sensitivity, independent music and effects volume, and reduced motion with local persistence   |
| **Local Play**                   | Play the complete campaign through a local server                                                     |

See [`docs/PRD.md`](docs/PRD.md) for the scope and known limitations.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="architecture"></a>

### Architecture

**The game** owns the screen state, timing and level progression. **Each level** supplies map and encounter data; the simulation updates actors, movement and combat. The camera and UI render the result.

| Module                                           | Responsibility                                                                     |
| ------------------------------------------------ | ---------------------------------------------------------------------------------- |
| `tools/export_campaign.py`                       | Exports map, spawn, collision, dialogue and encounter data from the original game. |
| `web/src/simulation.ts`, `web/src/navigation.ts` | Time-based combat and collision-safe movement.                                     |
| `web/src/world.ts`, `web/src/landscape.ts`       | Chase camera, terrain elevation, surface picking and distant scenery.              |
| `web/src/meshes.ts`, `web/src/scenery.ts`        | Animated characters, equipped models and landmarks.                                |

Contracts: [`docs/TRD.md`](docs/TRD.md).

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="project-structure"></a>

### Project Structure

```text
Survivor3D/
├── web/                 Three.js game
│   └── src/                 simulation and Three.js rendering
├── tools/               source-to-browser campaign exporter
├── app/                 source campaign definitions used by the exporter
├── assets/              original audio, fonts, images and maps
├── tests/               headless and browser checks
├── docs/                requirements, guides, decisions and images
├── .agents/skills/      shared repository-specific agent workflows
├── .github/             CI, issue and PR templates
├── .githooks/           opt-in pre-commit check
├── pyproject.toml       Python environment and Ruff checks
├── uv.lock              locked Python dependencies
├── requirements.txt     legacy installation compatibility
├── package.json         Bun workspace commands
├── bun.lock             locked development tooling
└── AGENTS.md            coding-agent entrypoint
```

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="tech-stack"></a>

### Tech Stack

| Layer               | Technology                                                |
| ------------------- | --------------------------------------------------------- |
| Languages           | TypeScript and Python 3.12                                |
| Browser Runtime     | Three.js and Vite                                         |
| Maps                | Tiled TMX/TSX, PyTMX 3.32                                 |
| Pixel Operations    | NumPy 2.2.3                                               |
| Python Dependencies | uv, `pyproject.toml`, `uv.lock`                           |
| Workspace           | Bun and Prettier                                          |
| Tests               | Bun, Playwright, Python `unittest`, dummy SDL video/audio |
| Tooling             | Ruff, Git hooks, GitHub Actions                           |
| Agents              | `AGENTS.md`, portable repo-local skills                   |

<p align="right"><a href="#readme-top">&uarr;</a></p>

<!-- GETTING STARTED -->

<a id="getting-started"></a>

## Getting Started

<a id="prerequisites"></a>

### Prerequisites

- Git and [uv](https://docs.astral.sh/uv/) (Python 3.12; uv can install it)
- A modern desktop browser with WebGL support, mouse and keyboard
- [Bun](https://bun.sh/) 1.4.2 for browser development, launch and checks

You do not need Node.js, a cloud account or API keys to play.

<a id="quick-setup"></a>

### Quick Setup

```sh
git clone https://github.com/TolongLabs/Survivor3D.git
cd Survivor3D
uv sync --locked
bun install --frozen-lockfile
bun run dev
```

Open the local URL printed by Vite.

<a id="play-the-game"></a>

### Play The Game

1. Open **How to play** for the field guide, or select **Play** for first-run tips. Choose **Controls** on the title or pause screen to change and save your hotkeys.
2. Press **Space** to advance the story dialogue.
3. Survive each level as the game progresses through the campaign.

| Action                   | Default control                |
| ------------------------ | ------------------------------ |
| Move                     | WASD or arrow keys             |
| Aim                      | Mouse                          |
| Fire                     | Left mouse button or F         |
| Switch in-game equipment | Number keys 1–7                |
| Pause                    | Escape or the HUD pause button |
| Advance dialogue         | Space                          |
| Orbit camera             | Right-drag or Q/E              |

Music starts with your first click or keypress. Open **Settings → Test sound effect** to check effects at your selected volume.

<a id="work-on-the-game"></a>

### Work On The Game (Development)

```sh
uv sync --locked
bun install --frozen-lockfile
bun run dev
```

Bun runs the workspace scripts, Vite serves the TypeScript browser game, and the Python exporter prepares its campaign assets. Use `bun run build` to produce the static browser build in `web/dist/`. The pre-commit gate is optional locally: `git config core.hooksPath .githooks`.

See [`docs/INSTALL.md`](docs/INSTALL.md) for troubleshooting.

<a id="run-tests"></a>

### Run Tests

```sh
uv sync --locked
bun install --frozen-lockfile
bun run check
```

The check runs lockfile validation, Ruff, campaign export and asset checks, the browser build and simulation tests, and documentation formatting. Run the browser campaign test separately: start `bun run dev:e2e` in one terminal, then run `bun run test:e2e` in a second terminal. Physical display and audio checks remain manual.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="operations"></a>

## Operations

Survivor3D runs in a desktop browser. Run from the repository root; keep the checked-in asset layout and exact path case. The exporter generates map data and local media at launch or build time. The [installation guide](docs/INSTALL.md) covers dependency setup, launch failures and headless verification.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="rules-across-modules"></a>

## Rules Across Modules

Every change follows [`docs/CONVENTIONS.md`](docs/CONVENTIONS.md) and [`AGENTS.md`](AGENTS.md).

| Rule                                | What It Means                                                                                          |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------ |
| **Game Owns Lifecycle**             | Keep screen changes and level progression in the game coordinator                                      |
| **Level Owns World State**          | Keep map setup and encounter data in the level layer; keep browser simulation independent of rendering |
| **Assets Use Exact Paths**          | Resolve bundled files from the root, with case-sensitive paths                                         |
| **One Python Dependency Authority** | Change `pyproject.toml` through uv and commit `uv.lock`; keep legacy pins in sync                      |
| **Offline Checks First**            | Run the bounded smoke suite before reporting a change complete                                         |
| **Small, Reviewable Changes**       | Preserve existing gameplay and update the relevant docs when behaviour changes                         |

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="engineering-highlights"></a>

## Engineering Highlights

- **Reproducible Setup.** Locked runtime dependencies, a pinned Python baseline and locked Bun tooling.
- **Real Asset Verification.** PyTMX loads every shipped campaign map; the browser exporter uses the original tilesets, collision geometry and encounter data.
- **Runtime Checks.** Deterministic input tests cover all six encounters. Chromium drives the campaign from the title screen to the ending.
- **Portable Agent Workflows.** One instruction root, shared skills and harness entrypoints.
- **Reviewable Delivery.** GitHub Actions runs the same checks as local development; decisions are recorded in `docs/decisions/`.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="documentation"></a>

## Documentation

| Question                             | Document                                                                   |
| ------------------------------------ | -------------------------------------------------------------------------- |
| Why does this project exist?         | [`docs/BRIEF.md`](docs/BRIEF.md)                                           |
| What does the game do?               | [`docs/PRD.md`](docs/PRD.md)                                               |
| How is it built and tested?          | [`docs/TRD.md`](docs/TRD.md)                                               |
| Why is it built this way?            | [`docs/decisions/`](docs/decisions/README.md)                              |
| How do I install or troubleshoot it? | [`docs/INSTALL.md`](docs/INSTALL.md)                                       |
| What are the house rules?            | [`docs/CONVENTIONS.md`](docs/CONVENTIONS.md)                               |
| How do coding agents work here?      | [`AGENTS.md`](AGENTS.md), [`docs/agents/skills.md`](docs/agents/skills.md) |
| How do I report a vulnerability?     | [`SECURITY.md`](SECURITY.md)                                               |

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="contributing"></a>

## Contributing

Start with an issue, work on a branch, run `bun run check`, open a pull request and rebase merge after CI passes. See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

<p align="right"><a href="#readme-top">&uarr;</a></p>

<!-- MAINTAINERS -->

<a id="maintainers"></a>

## Maintainers

<div align="center">
<table>
  <tr>
    <td align="center" valign="top">
      <a href="https://github.com/AlaskanTuna"><img src="https://github.com/AlaskanTuna.png?size=176" width="88" alt="AlaskanTuna" /></a><br />
      <a href="https://github.com/AlaskanTuna"><b>@AlaskanTuna</b></a>
    </td>
    <td align="center" valign="top">
      <b>@limyk-0409</b><br />
      <a href="https://github.com/TolongLabs/Survivor3D/blob/d8da03b03ebbcfb1281ab6d499f1b6987327c6a4/README.md#contributors">Historical contributor credit</a>
    </td>
    <td align="center" valign="top">
      <a href="https://github.com/c3638"><img src="https://github.com/c3638.png?size=176" width="88" alt="c3638" /></a><br />
      <a href="https://github.com/c3638"><b>@c3638</b></a>
    </td>
  </tr>
</table>
</div>

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="ai-disclosure"></a>

## AI Disclosure

The workspace modernization, browser port and README were developed with coding-agent assistance. Agents follow [`AGENTS.md`](AGENTS.md) and the same checks as other contributors. The GitHub banner is AI-generated promotional art; the screenshots are rendered by the game itself.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<!-- LICENCE -->

<a id="licence"></a>

## Licence

Copyright (c) 2025 Lim Yuh Kang & Hee Zi Jie.
[MIT Licence](LICENSE).

The original project's licence and attribution are retained. No additional rights to third-party assets are asserted.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<!-- ACKNOWLEDGEMENTS -->

<a id="acknowledgements"></a>

## Acknowledgements

- [limyk-0409](https://github.com/TolongLabs/Survivor3D/blob/d8da03b03ebbcfb1281ab6d499f1b6987327c6a4/README.md#contributors), for the level structure and enemy behaviour in the original game (historical credit; profile no longer resolves).
- [c3638](https://github.com/c3638), for special effects and audio integration in the original game.
- [Three.js](https://threejs.org/), [Tiled](https://www.mapeditor.org/) and [PyTMX](https://github.com/bitcraft/pytmx), for rendering and map tooling.
- [Shields.io](https://shields.io), for the badges.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<!-- MARKDOWN LINKS & IMAGES -->

[ci-badge]: https://img.shields.io/github/actions/workflow/status/TolongLabs/Survivor3D/ci.yml?branch=main&style=for-the-badge&label=CI
[ci-url]: https://github.com/TolongLabs/Survivor3D/actions/workflows/ci.yml
[licence-badge]: https://img.shields.io/badge/Licence-MIT-7C3AED?style=for-the-badge
[licence-url]: LICENSE
[python-badge]: https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/
[uv-badge]: https://img.shields.io/badge/uv-261230?style=for-the-badge&logo=uv&logoColor=white
[uv-url]: https://docs.astral.sh/uv/
[bun-badge]: https://img.shields.io/badge/Bun-1.4.2-F9F1E1?style=for-the-badge&logo=bun&logoColor=black
[bun-url]: https://bun.sh/
[ruff-badge]: https://img.shields.io/badge/Ruff-0.11.13-D7FF64?style=for-the-badge&logo=ruff&logoColor=black
[ruff-url]: https://docs.astral.sh/ruff/
