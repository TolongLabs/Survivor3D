# ADR 0001: Locked desktop workspace

Status: accepted

## Context

The original project launches directly from Python files and has three pinned runtime dependencies. Its assets load through relative paths. A repeatable workspace should preserve that runtime rather than replace the game engine.

## Decision

- Use Python 3.12 and uv with committed `uv.lock` for the non-package desktop application.
- Retain `requirements.txt` as a compatibility list of the three original runtime pins.
- Use Bun scripts for development commands and Prettier for maintained documentation and config; commit `bun.lock`.
- Use high-signal Ruff lint checks, without a broad rewrite or formatter pass on the legacy game.
- Use a bounded SDL-dummy smoke test and CI gate. Make the local pre-commit hook opt-in.

## Consequences

A repeatable development check does not depend on desktop hardware, but an interactive session still does. Maintain consistency with the compatibility pins if runtime dependencies change. JavaScript tooling is a development convenience, not part of the game runtime.
