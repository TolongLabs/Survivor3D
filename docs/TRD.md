# Technical reference

## Runtime

Python 3.12 is the supported development baseline. The game uses Pygame CE, PyTMX and NumPy at the versions recorded in [pyproject.toml](../pyproject.toml). Bun runs development tasks and Markdown formatting; the game itself does not require JavaScript.

## Module map

| Module                                                           | Responsibility                                                       |
| ---------------------------------------------------------------- | -------------------------------------------------------------------- |
| [main.py](../app/main.py), [game.py](../app/game.py)             | Entry point, game loop, state transitions, score and level lifecycle |
| [level.py](../app/level.py), [camera.py](../app/camera.py)       | Tiled maps, sprite groups, enemy spawning and camera                 |
| [player.py](../app/player.py), [enemy.py](../app/enemy.py)       | Movement, animation, collisions and health                           |
| [weapon.py](../app/weapon.py), [obstacle.py](../app/obstacle.py) | Weapon selection, projectiles, effects and collision sprites         |
| [ui.py](../app/ui.py), [shader.py](../app/shader.py)             | Screens, HUD, dialogue and visual effects                            |
| [config.py](../app/config.py), [constant.py](../app/constant.py) | Numeric settings, asset paths, labels, dialogue and map definitions  |

`main.py` constructs `Game` and enters its event loop. The game initializes Pygame display and audio, updates state and renders frames. `Game.initialize_level()` constructs the selected level and connects it to the sprite groups and HUD. The configured sequence contains six levels; the unused `LevelSeven` placeholder in `level.py` is not a playable stage.

## Resources

- [assets/maps/](../assets/maps/) contains six TMX files, their TSX tilesets and tile graphics.
- [assets/images/](../assets/images/) holds characters, weapons, UI and backgrounds.
- [assets/audio/](../assets/audio/) and [assets/fonts/](../assets/fonts/) hold local runtime resources.

Paths in the source are relative to the repository root. Launch there so image, font and audio paths resolve. Preserve exact filename capitalization, especially on Linux. Keep TMX, TSX and image references consistent.

## Verification

The headless smoke test initializes SDL dummy video and audio drivers before importing the game. It exercises bounded startup and loading without entering the full event loop. A desktop run is still needed for display, input, audible output and campaign playtesting.

See [Install](INSTALL.md) and [Commands](agents/commands.md).
