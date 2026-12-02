# Installation

## Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) for Python and dependencies.
- [Bun](https://bun.sh/docs/installation) for repository tasks.
- Git and a graphical desktop to play; headless checks do not need a display.

## Set up

```sh
git clone https://github.com/TolongLabs/Survivor3D.git
cd Survivor3D
uv python install 3.12
uv sync --locked
bun install --frozen-lockfile
```

## Play

From the repository root:

```sh
bun run dev
```

The equivalent Python command is `uv run --locked python app/main.py`. A compatibility installation using Python 3.12 in a virtual environment and `pip install -r requirements.txt` is available for players who do not use uv or Bun. Then run `python app/main.py` from the repository root. The requirements file lists the original runtime pins only; it is not the development lockfile.

## Check

```sh
bun run check
```

See [Commands](agents/commands.md) for individual tasks. To enable the local opt-in pre-commit check:

```sh
git config core.hooksPath .githooks
```

To remove that repository-specific override, use `git config --unset core.hooksPath`.

## Troubleshooting

| Symptom                               | Action                                                                                                     |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| File not found under assets           | Run from the repository root and check exact filename case.                                                |
| Python dependency unavailable         | Confirm Python 3.12 and run `uv sync --locked`.                                                            |
| Display or mixer initialization fails | Play on a desktop with usable video and audio. Run `bun run test` to exercise headless startup separately. |
| Formatter reports files               | Run `bun run format`, then inspect the changes.                                                            |
