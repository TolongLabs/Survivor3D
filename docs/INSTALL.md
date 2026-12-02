# Installation

## Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) for Python and dependencies.
- [Bun](https://bun.sh/docs/installation) for browser launch, builds and repository tasks.
- Git, a modern desktop browser with WebGL support, mouse and keyboard for browser play; a graphical desktop with SDL support for classic play.

## Set up

```sh
git clone https://github.com/TolongLabs/Survivor3D.git
cd Survivor3D
uv python install 3.12
uv sync --locked
bun install --frozen-lockfile
```

## Play

Play the hosted game on a desktop or laptop with a keyboard and mouse. Phones and tablets display a desktop-required screen. [Play Survivor3D](https://survivor3d-three.vercel.app/).

To start the browser game locally, run this from the repository root:

```sh
bun run dev
```

Open the local URL printed by Vite. The launch command prepares campaign data and media from the original game.

To launch the classic Pygame edition instead:

```sh
bun run classic
```

The equivalent Python command is `uv run --locked python app/main.py`. A compatibility installation using Python 3.12 in a virtual environment and `pip install -r requirements.txt` is available for classic players who do not use uv or Bun. Then run `python app/main.py` from the repository root. The requirements file lists the original runtime pins only; it is not the development lockfile.

## Build and check

```sh
bun run build
bun run check
```

The browser build writes static files to `web/dist/`. Serve them locally with `bun run preview`. See [Commands](agents/commands.md) for individual tasks.

For a real-browser campaign check:

1. Install the test browser with `bunx playwright-core install chromium`, or set `CHROMIUM_PATH` to an existing Chromium executable.
2. Start `bun run dev:e2e` and leave it running.
3. From a second terminal, run `bun run test:e2e`.

The test writes screenshots and a report to `.git/campaign-qa/` by default. Pull requests and manual CI runs also exercise this path in Chromium and keep the `campaign-qa` artifact for seven days.

To enable the local opt-in pre-commit check:

```sh
git config core.hooksPath .githooks
```

To remove that repository-specific override, use `git config --unset core.hooksPath`.

## Publish a desktop build

Maintainers deploy from the repository root with the Vercel CLI, Bun and uv installed. The project is `survivor3d` in the **Personal** workspace. Build locally so the campaign exporter has its locked Python environment.

```sh
vercel link --project survivor3d --scope heezijie2004-4778s-projects
vercel pull --yes --environment=production --scope heezijie2004-4778s-projects
vercel build --prod --scope heezijie2004-4778s-projects
vercel deploy --prebuilt --prod --scope heezijie2004-4778s-projects
```

## Troubleshooting

| Symptom                                       | Action                                                                                                     |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| File not found under assets                   | Run from the repository root and check exact filename case.                                                |
| Python dependency unavailable                 | Confirm Python 3.12 and run `uv sync --locked`.                                                            |
| Browser dependency unavailable                | Run `bun install --frozen-lockfile` and retry.                                                             |
| Browser cannot render the scene               | Confirm the browser has WebGL support and hardware acceleration enabled.                                   |
| Classic display or mixer initialization fails | Play on a desktop with usable video and audio. Run `bun run test` to exercise headless startup separately. |
| Formatter reports files                       | Run `bun run format`, then inspect the changes.                                                            |
