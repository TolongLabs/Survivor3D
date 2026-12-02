# Product requirements

This describes the game in both editions. The browser edition uses an elevated chase camera; the classic edition retains its top-down camera.

## Player journey

| Stage    | Expected behavior                                                                                                            |
| -------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Start    | Open the title screen and choose Play.                                                                                       |
| Story    | Read Veyra's dialogue and advance with Space.                                                                                |
| Combat   | Move with WASD or arrow keys, aim with the mouse and fire with the left mouse button. Select weapons with keys 1–7.          |
| Survival | Manage health and shield, navigate obstacles and clear enemies. Pause using the HUD button or Escape in the browser edition. |
| Progress | Continue from the score screen to the next level, or restart after death.                                                    |
| Finish   | After level six, proceed to the ending scene.                                                                                |

Browser movement is camera-relative and independent of aiming. Orbit with right mouse drag or Q/E; Escape pauses or returns to the previous screen. Open browser settings from the title or pause menu. Settings provide persistent camera sensitivity, separate music and sound effect volumes, reduced motion and restore defaults.

## Campaign

The configured sequence in [game.py](../app/game.py) and [constant.py](../app/constant.py) is:

| Level | Map                | Enemy count |
| ----- | ------------------ | ----------- |
| 1     | Stranded Island    | 15          |
| 2     | Overgrown Hamlet   | 30          |
| 3     | Cursed Wasteland   | 40          |
| 4     | Sunken Canals      | 50          |
| 5     | Icy Vaults         | 60          |
| 6     | Celestite Facility | 85          |

## Maintenance acceptance

- A modern WebGL desktop browser can launch the 3D edition locally, and a supported Python environment can launch the classic edition from the repository root.
- Classic headless checks can initialize the title and first level; all six bundled maps remain readable by the map loader and browser exporter.
- Browser simulation checks can clear all six levels with normal inputs and verify combat and collision invariants.
- The real-browser campaign test exercises progression without debug win flags. Audio, visual presentation and input remain subject to interactive testing on target hardware.
- Changes retain existing game mechanics unless explicitly scoped otherwise.
