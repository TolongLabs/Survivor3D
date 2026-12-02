# Repository commands

Run commands from the repository root. See [Install](../INSTALL.md) for initial setup.

| Command                         | Purpose                                            |
| ------------------------------- | -------------------------------------------------- |
| `uv sync --locked`              | Install locked Python dependencies.                |
| `bun install --frozen-lockfile` | Install locked development tooling.                |
| `bun run dev`                   | Launch the desktop game.                           |
| `bun run test`                  | Run bounded headless smoke tests.                  |
| `bun run lint`                  | Run Ruff's configured checks.                      |
| `bun run format:check`          | Check maintained Markdown and config formatting.   |
| `bun run format`                | Apply maintained Markdown and config formatting.   |
| `bun run check`                 | Check the Python lock, lint, tests and formatting. |

The test command uses `uv run --locked python -m unittest discover -s tests -v`. It exercises game initialization without a physical display or speakers; it never starts the indefinite game loop.

For a launch failure, distinguish dependency installation, resource loading and SDL initialization. Record the failing command and output before changing source.
