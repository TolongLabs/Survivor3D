# Repository commands

Run commands from the repository root. See [Install](../INSTALL.md) for initial setup.

| Command                         | Purpose                                                                                    |
| ------------------------------- | ------------------------------------------------------------------------------------------ |
| `uv sync --locked`              | Install locked Python dependencies.                                                        |
| `bun install --frozen-lockfile` | Install locked browser dependencies and development tooling.                               |
| `bun run dev`                   | Launch the 3D browser development server.                                                  |
| `bun run classic`               | Launch the classic Pygame desktop game.                                                    |
| `bun run build`                 | Export campaign assets, type-check and build static browser files.                         |
| `bun run preview`               | Serve the built browser files locally.                                                     |
| `bun run test`                  | Run bounded Python smoke and campaign-export tests.                                        |
| `bun run test:web`              | Run browser simulation tests against generated campaign data.                              |
| `bun run dev:e2e`               | Launch the browser server for end-to-end checks.                                           |
| `bun run test:e2e`              | Drive the campaign in a real browser; run in a second terminal while `dev:e2e` is active.  |
| `bun run lint`                  | Run Ruff's configured checks.                                                              |
| `bun run format:check`          | Check maintained Markdown and config formatting.                                           |
| `bun run format`                | Apply maintained Markdown and config formatting.                                           |
| `bun run check`                 | Check the Python lock, lint, Python tests, browser build, simulation tests and formatting. |

The Python test command uses `uv run --locked python -m unittest discover -s tests -v`. It exercises game initialization without a physical display or speakers; it never starts the indefinite game loop. Generate browser campaign data with `bun run prepare:worlds` before running `test:web` directly on a clean checkout. Launch and build commands already do this.

For a launch failure, distinguish dependency installation, resource loading, SDL initialization and browser WebGL initialization. Record the failing command and output before changing source.
