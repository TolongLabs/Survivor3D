# Product requirements

This describes the current implementation, not a promise of future features.

## Player journey

| Stage    | Expected behavior                                                                                                   |
| -------- | ------------------------------------------------------------------------------------------------------------------- |
| Start    | Open the title screen and choose Play.                                                                              |
| Story    | Read Veyra's dialogue and advance with Space.                                                                       |
| Combat   | Move with WASD or arrow keys, aim with the mouse and fire with the left mouse button. Select weapons with keys 1–7. |
| Survival | Manage health and shield, navigate obstacles and clear enemies. Pause using the HUD button.                         |
| Progress | Continue from the score screen to the next level, or restart after death.                                           |
| Finish   | After level six, proceed to the ending scene.                                                                       |

## Campaign

The configured sequence in [game.py](../app/game.py) and [constant.py](../app/constant.py) is:

| Level | Map                |
| ----- | ------------------ |
| 1     | Stranded Island    |
| 2     | Overgrown Hamlet   |
| 3     | Cursed Wasteland   |
| 4     | Sunken Canals      |
| 5     | Icy Vaults         |
| 6     | Celestite Facility |

## Maintenance acceptance

- A supported Python environment can launch the desktop game from the repository root.
- Automated checks can load the title screen and first level without a physical display or speakers.
- All six bundled maps remain readable by the game's map loader.
- Changes retain existing game mechanics unless explicitly scoped otherwise.

Headless checks do not establish that every level is completable or that audio and graphics behave identically on all hardware. Test those experiences interactively when relevant.
