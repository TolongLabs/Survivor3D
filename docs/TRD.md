# Technical reference

## Runtime

The 3D edition uses TypeScript, Three.js and Vite. Bun installs locked browser dependencies, launches the local development server and runs checks. Python 3.12 is the supported baseline for the classic game and campaign exporter. The classic edition uses Pygame CE, PyTMX and NumPy at the versions recorded in [pyproject.toml](../pyproject.toml).

## Browser module map

| Module                                                                 | Responsibility                                                                                       |
| ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| [export_campaign.py](../tools/export_campaign.py)                      | Reads the canonical Python campaign and Tiled maps, generates browser campaign data and local media. |
| [types.ts](../web/src/types.ts)                                        | Shared campaign, level, spawn and collision data types.                                              |
| [simulation.ts](../web/src/simulation.ts)                              | Time-based movement, spawning, weapon behavior, enemy attacks, health, shield, score and outcomes.   |
| [navigation.ts](../web/src/navigation.ts)                              | Collision-safe movement and grid-based enemy routing.                                                |
| [world.ts](../web/src/world.ts)                                        | Chase camera, world projection, scene management and visual effects.                                 |
| [meshes.ts](../web/src/meshes.ts), [scenery.ts](../web/src/scenery.ts) | Animated actors and 3D landmarks.                                                                    |

One world unit is one source tile (64 pixels): X increases right, Z increases south, and Y is vertical in the rendered world. The exporter converts the original collision rectangles, taking rotated boxes into account. The browser constructs each stage as a triangulated height field with a continuous apron around the play area. Actor feet, effects, camera tracking and aiming sample the same surface. Broad ground colors and architectural panels use the source TMX/TSX art. Distant geometry gives each stage a skyline. On stage load, the renderer extracts convex footprints from the bases of solid scenery and architecture. Movement, enemy navigation and projectile sweeps share those footprints. Walkable relief and tree crowns do not create invisible walls.

Simulation advances separately from rendering. Ordinary projectiles stop at the first actor or solid cover. Explosives detonate on contact. Aiming tests the enemy mesh before the ground behind it. Enemy movement uses a shared navigation grid with collision-safe relocation for distant or trapped enemies. The exporter reads the seven weapon tunings, enemy attack frames and player stats from the classic source. Stage one resets the score on retry. Later stages keep the points earned before death, as in the classic game.

## Classic module map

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

Launch from the repository root so source asset paths resolve. Preserve exact filename capitalization, especially on Linux. Keep TMX, TSX and image references consistent. The browser exporter writes local generated files to `web/generated/` and `web/public/media/`; do not edit or commit generated output.

## Verification

The classic headless smoke test initializes SDL dummy video and audio drivers before importing the game. The browser simulation tests exercise the six maps with normal inputs, combat mechanics and collision invariants. The separate browser campaign test exercises actual browser input and progression. A classic desktop run and physical audio checks are still needed to assess display, input and audible playback on the target hardware.

See [Install](INSTALL.md) and [Commands](agents/commands.md).

The browser uses a Vorbis copy of the original Stranded Island music with 30 dB of gain. The original WAV peaks at −35.5 dBFS. The browser copy brings it into the range of the other stage tracks before the player’s music volume is applied.
