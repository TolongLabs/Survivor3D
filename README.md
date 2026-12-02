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
    A story-driven pixel-art survival shooter across six worlds shaped by NexPrime.
    <br />
    <a href="#quick-setup"><strong>Quick Setup &rarr;</strong></a>
    &middot;
    <a href="#play-the-game">Play The Game</a>
    &middot;
    <a href="#screenshots">Screenshots</a>
    &middot;
    <a href="#documentation">Documentation</a>
    &middot;
    <a href="https://github.com/TolongLabs/Survivor3D/issues/new/choose">Report A Bug</a>
    <br />
  </p>

[![Release][release-badge]][release-url]
[![CI][ci-badge]][ci-url]
[![Licence][licence-badge]][licence-url]
[![Python][python-badge]][python-url]
[![Pygame CE][pygame-badge]][pygame-url]
[![PyTMX][pytmx-badge]][pytmx-url]
[![NumPy][numpy-badge]][numpy-url]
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

Survivor3D is the home of **Survivor**, a 2D top-down desktop survival game built with Python and Pygame CE. It began as a group programming assignment in late 2024.

The world has fallen to ruin. With Veyra as your guide, travel from Stranded Island to Celestite Facility through **six distinct levels**, each with its own terrain, story beats and enemies.

The game runs locally without an account, server or network connection. The modernized workspace keeps the original game and assets while making development reproducible for humans and coding agents.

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

<p align="center">
  <img src="docs/images/dialogue.webp" alt="Veyra's opening dialogue: Awaken, survivor. The world has fallen to ruin." width="100%" />
</p>

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="screenshots"></a>

### Screenshots

Actual 1280 × 720 frames captured from the current Pygame game using SDL's headless display driver. The banner above is original promotional artwork, not a game screenshot.

<p align="center">
  <img src="docs/images/gameplay.webp" alt="Stranded Island showing the player, health and shield bars, score, enemy counter and on-screen control hints" width="100%" />
</p>

[Gameplay](docs/images/gameplay.webp) · [Title Screen](docs/images/title.webp) · [Opening Dialogue](docs/images/dialogue.webp)

<table>
  <tr>
    <td width="50%" valign="top" align="left">
      <img src="docs/images/title.webp" alt="Survivor title screen with a ruined arch and menu" width="100%" />
      <br />
      <strong>Title Screen</strong> · Enter the world of Survivor.
    </td>
    <td width="50%" valign="top" align="left">
      <img src="docs/images/dialogue.webp" alt="Opening Veyra dialogue with purple pixel-art portrait" width="100%" />
      <br />
      <strong>Story Dialogue</strong> · Discover what happened to the world.
    </td>
  </tr>
</table>

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="how-a-run-works"></a>

### How A Run Works

<p align="center">
  <img src="docs/images/game-loop.svg" alt="Game loop: input, update world state, draw sprites and HUD, present the frame, repeat" width="100%" />
</p>

1. **Receive.** Pygame reads events, movement and mouse input.
2. **Update.** `Game` advances the current screen and `Level` updates the world and sprites.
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
| **Pixel-Art Presentation**       | Animated sprites, tile maps, layered camera, HUD, music and sound effects                             |
| **Local Play**                   | Desktop gameplay without a service, account or API key                                                |

See [`docs/PRD.md`](docs/PRD.md) for the scope and known limitations.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="architecture"></a>

### Architecture

**The game** owns the screen state, timing and level progression. **Each level** owns its map, world entities and gameplay state. The camera and UI render the result.

| Item       | Value                                                                 |
| ---------- | --------------------------------------------------------------------- |
| Entrypoint | `app/main.py` → `Game.run()`                                          |
| Screens    | `app/game.py`, `app/ui.py`                                            |
| World      | `app/level.py`, Tiled TMX/TSX maps and sprite groups                  |
| Entities   | `app/player.py`, `app/enemy.py`, `app/weapon.py`, `app/obstacle.py`   |
| Rendering  | `app/camera.py`, `app/shader.py`, Pygame surfaces                     |
| Settings   | `app/config.py` (gameplay values), `app/constant.py` (paths and text) |

Contracts: [`docs/TRD.md`](docs/TRD.md).

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="project-structure"></a>

### Project Structure

```text
Survivor3D/
├── app/                 desktop game
│   ├── main.py              entrypoint
│   ├── game.py              screen state, lifecycle and loop
│   ├── level.py             levels and map loading
│   ├── player.py            player state and movement
│   ├── enemy.py             enemy sprites and behaviours
│   ├── weapon.py            in-game equipment
│   ├── camera.py            layered rendering
│   ├── obstacle.py          tiles and collision sprites
│   ├── shader.py            surface effects
│   ├── ui.py                screens, HUD and dialogue
│   ├── config.py            gameplay configuration
│   └── constant.py          paths, labels and story text
├── assets/              original audio, fonts, images and maps
├── tests/               headless integration checks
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

| Layer               | Technology                               |
| ------------------- | ---------------------------------------- |
| Language            | Python 3.12                              |
| Game Runtime        | Pygame CE 2.5.3 and SDL                  |
| Maps                | Tiled TMX/TSX, PyTMX 3.32                |
| Pixel Operations    | NumPy 2.2.3                              |
| Python Dependencies | uv, `pyproject.toml`, `uv.lock`          |
| Workspace           | Bun and Prettier                         |
| Tests               | Python `unittest`, dummy SDL video/audio |
| Tooling             | Ruff, Git hooks, GitHub Actions          |
| Agents              | `AGENTS.md`, portable repo-local skills  |

<p align="right"><a href="#readme-top">&uarr;</a></p>

<!-- GETTING STARTED -->

<a id="getting-started"></a>

## Getting Started

The current source is installed through uv. [v1.0.0 — Pygame Edition](https://github.com/TolongLabs/Survivor3D/releases/tag/v1.0.0) remains available as the original published release.

<a id="prerequisites"></a>

### Prerequisites

- Git and [uv](https://docs.astral.sh/uv/) (Python 3.12; uv can install it)
- A desktop session with an SDL-compatible display and audio device for interactive play
- [Bun](https://bun.sh/) 1.4.2 for development commands and checks

You do not need Node.js, a cloud account or API keys to play.

<a id="quick-setup"></a>

### Quick Setup

```sh
git clone https://github.com/TolongLabs/Survivor3D.git
cd Survivor3D
uv sync --locked
uv run --locked python app/main.py
```

Run from the repository root so the original asset paths resolve correctly. uv creates the local Python environment and installs locked dependencies.

<a id="play-the-game"></a>

### Play The Game

1. Open the title screen and select **Play**.
2. Press **Space** to advance the story dialogue.
3. Survive each level as the game progresses through the campaign.

| Action                   | Control                              |
| ------------------------ | ------------------------------------ |
| Move                     | WASD or arrow keys                   |
| Aim                      | Mouse                                |
| In-game action           | Left mouse button                    |
| Switch in-game equipment | Number keys 1–7                      |
| Pause                    | Pause button in the top-right corner |
| Advance dialogue         | Space                                |

<a id="work-on-the-game"></a>

### Work On The Game (Development)

```sh
uv sync --locked
bun install --frozen-lockfile
bun run dev
```

Bun runs the workspace scripts; Python and Pygame run the game. The pre-commit gate is optional locally: `git config core.hooksPath .githooks`.

See [`docs/INSTALL.md`](docs/INSTALL.md) for the pip-compatible fallback and troubleshooting.

<a id="run-tests"></a>

### Run Tests

```sh
uv sync --locked
bun install --frozen-lockfile
bun run check
```

The check runs lockfile validation, Ruff, offline integration tests and documentation formatting. It initializes the real game, renders the title and first level, and loads all six campaign maps without opening a window.

Full campaign playthroughs and physical display/audio checks remain manual.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="operations"></a>

## Operations

Survivor is a local desktop application. Run from the repository root; keep the checked-in asset layout and exact path case. The [installation guide](docs/INSTALL.md) covers dependency setup, launch failures and headless verification.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="rules-across-modules"></a>

## Rules Across Modules

Every change follows [`docs/CONVENTIONS.md`](docs/CONVENTIONS.md) and [`AGENTS.md`](AGENTS.md).

| Rule                                | What It Means                                                                     |
| ----------------------------------- | --------------------------------------------------------------------------------- |
| **Game Owns Lifecycle**             | Keep screen changes and level progression in the game coordinator                 |
| **Level Owns World State**          | Keep map setup, sprite groups and level completion in the level layer             |
| **Assets Use Exact Paths**          | Resolve bundled files from the root, with case-sensitive paths                    |
| **One Python Dependency Authority** | Change `pyproject.toml` through uv and commit `uv.lock`; keep legacy pins in sync |
| **Offline Checks First**            | Run the bounded smoke suite before reporting a change complete                    |
| **Small, Reviewable Changes**       | Preserve existing gameplay and update the relevant docs when behaviour changes    |

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="engineering-highlights"></a>

## Engineering Highlights

- **Reproducible Setup.** Locked runtime dependencies, a pinned Python baseline and locked Bun tooling.
- **Real Asset Verification.** PyTMX loads every shipped campaign map with its external tilesets and entity layers.
- **Headless Render Check.** SDL dummy drivers initialize the actual title, level, dialogue and HUD.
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
      <a href="https://github.com/TolongLabs"><img src="https://github.com/TolongLabs.png?size=176" width="88" alt="TolongLabs" /></a><br />
      <a href="https://github.com/TolongLabs"><b>TolongLabs</b></a>
    </td>
  </tr>
</table>
</div>

<p align="right"><a href="#readme-top">&uarr;</a></p>

<a id="ai-disclosure"></a>

## AI Disclosure

The workspace modernization and README were developed with coding-agent assistance. Agents follow [`AGENTS.md`](AGENTS.md) and the same checks as other contributors. The GitHub banner is AI-generated promotional art; the screenshots are rendered by the game itself.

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

- [limyk-0409](https://github.com/limyk-0409), for the level structure and enemy behaviour in the original group project.
- [c3638](https://github.com/c3638), for special effects and audio integration in the original group project.
- [Pygame Community Edition](https://pyga.me/), [Tiled](https://www.mapeditor.org/) and [PyTMX](https://github.com/bitcraft/pytmx), for the game and map tooling.
- [Shields.io](https://shields.io), for the badges.

<p align="right"><a href="#readme-top">&uarr;</a></p>

<!-- MARKDOWN LINKS & IMAGES -->

[release-badge]: https://img.shields.io/github/v/release/TolongLabs/Survivor3D?style=for-the-badge
[release-url]: https://github.com/TolongLabs/Survivor3D/releases
[ci-badge]: https://img.shields.io/github/actions/workflow/status/TolongLabs/Survivor3D/ci.yml?branch=main&style=for-the-badge&label=CI
[ci-url]: https://github.com/TolongLabs/Survivor3D/actions/workflows/ci.yml
[licence-badge]: https://img.shields.io/badge/Licence-MIT-7C3AED?style=for-the-badge
[licence-url]: LICENSE
[python-badge]: https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/
[pygame-badge]: https://img.shields.io/badge/Pygame_CE-2.5.3-2D9B65?style=for-the-badge
[pygame-url]: https://pyga.me/
[pytmx-badge]: https://img.shields.io/badge/PyTMX-3.32-489B51?style=for-the-badge
[pytmx-url]: https://github.com/bitcraft/pytmx
[numpy-badge]: https://img.shields.io/badge/NumPy-2.2.3-013243?style=for-the-badge&logo=numpy&logoColor=white
[numpy-url]: https://numpy.org/
[uv-badge]: https://img.shields.io/badge/uv-261230?style=for-the-badge&logo=uv&logoColor=white
[uv-url]: https://docs.astral.sh/uv/
[bun-badge]: https://img.shields.io/badge/Bun-1.4.2-F9F1E1?style=for-the-badge&logo=bun&logoColor=black
[bun-url]: https://bun.sh/
[ruff-badge]: https://img.shields.io/badge/Ruff-0.11.13-D7FF64?style=for-the-badge&logo=ruff&logoColor=black
[ruff-url]: https://docs.astral.sh/ruff/
