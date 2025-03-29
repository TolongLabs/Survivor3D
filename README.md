# Survivor - A Top-Down Shooter Adventure

## Overview

"Survivor" is a top-down shooter game built using Python and Pygame CE, originally developed as a group project for a programming assignment. In this game, players navigate through five distinct levels, battling waves of enemies using a variety of weapons, from pistols to rocket launchers. The game features a compelling narrative about surviving in a post-apocalyptic world ravaged by NexPrime, delivered through dialogue with a companion character, Veyra. This repository is my personal fork of the original project, where I plan to experiment with new features, enhancements, and updates independently.

## Features

- **Five Unique Levels:** Explore diverse environments, including Stranded Island, Overgrown Hamlet, Cursed Wasteland, Sunken Canals, and Icy Vaults, each with its own map and enemy types.
- **Weapon Variety:** Wield seven weapons—Revolver, M1911, SCAR-L, AK-47, Remington M10 shotgun, RPG, and M32 Grenade Launcher—each with distinct mechanics like spread shots and explosions.
- **Dynamic Combat:** Face seven enemy types (e.g., Blue Orc, Magma Slime) with unique stats, movement, and attack patterns, including teleportation for distant foes.
- **Player Feedback:** Experience visual effects like a low-health vignette and a "hurt" animation with invulnerability frames when taking damage.
- **UI and Audio:** Enjoy a polished interface with health bars, enemy counters, and immersive sound effects/music for actions and level progression.
- **Story and Progression:** Follow a narrative through dialogue, culminating in an ending scene after defeating the final level.

## Installation

1. **Clone the Repository:**

   ```bash
   git clone https://github.com/AlaskanTuna/Survivor.git
   cd survivor
   ```
2. **Install Dependencies:**
   Ensure you have Python 3.8+ installed, then run:

   ```bash
   pip install -r requirements.txt
   ```

   Required packages:

   - `pygame-ce==2.5.3`
   - `PyTMX==3.32`
   - `numpy==2.2.3`
3. **Run the Game:**

   ```bash
   python app/main.py
   ```

## Gameplay

- **Controls:**

  - Move: WASD keys
  - Aim: Mouse cursor
  - Shoot: Left mouse button
  - Switch Weapons: Number keys 1-7
  - Pause: Click the pause button (top-right corner)
  - Dialogue: Press SPACE to advance
- **Objective:**
  Survive enemy hordes across five levels, defeating all enemies to progress. Manage health and shield, and adapt to increasing difficulty.

## Current State

This fork reflects the completed group project as submitted, featuring fully functional levels, combat mechanics, UI and audio integration. The game is playable from start to finish, with a title screen, level transitions, and an ending scene. The codebase is structured across multiple files (`app/` directory) for modularity, with assets (maps, images, audio) stored in `assets/`.

## Future Plans

- Add new weapons (e.g., a flamethrower or laser gun) with unique effects.
- Introduce additional enemy types or boss encounters.
- Enhance visual effects, such as particle systems for explosions or weather effects on maps.
- Experiment with gameplay mechanics, like a skill tree or power-ups.
- Optimize performance and refactor code for scalability.

## Contributors

The core development of "Survivor" up to this point was a collaborative effort. I’d like to acknowledge my group members for their contributions:

- **[limyk-0409](https://github.com/limyk-0409):** Instrumental in designing the level structure and enemy AI behaviors, laying the groundwork for engaging gameplay.
- **[c3638](https://github.com/c3638):** Key contributor to the special effects and audio integration, enhancing the game’s immersion.