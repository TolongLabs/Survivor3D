"""Bounded integration checks: exercise real assets without opening a window."""

import os
from pathlib import Path
import sys
import unittest

# Match app/main.py's import path and use dummy SDL drivers before importing pygame.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

import pygame
from pytmx.util_pygame import load_pygame

import config
import constant
from game import Game
from level import LevelOne


class GameSmokeTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(pygame.quit)

    def test_title_and_first_level_render(self):
        game = Game()
        self.assertEqual(pygame.display.get_driver(), "dummy")
        self.assertTrue(pygame.mixer.get_init())
        self.assertEqual(game.current_screen, constant.SCREEN_TITLE)
        self.assertEqual(
            game.display_surface.get_size(),
            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
        )
        game.render()

        # Initialize a real level, without entering Game.run()'s infinite loop.
        game.initialize_level(1)
        self.assertIsInstance(game.level, LevelOne)
        self.assertEqual(game.current_level_number, 1)
        self.assertIn(game.level.player, game.all_sprites)
        self.assertTrue(game.level.spawn_positions)
        self.assertTrue(game.collision_sprites)
        self.assertIsNotNone(game.level.weapon_manager)
        self.assertGreater(game.level.total_enemies, 0)
        game.current_screen = constant.SCREEN_GAME
        game.render()  # introductory dialogue
        game.level.start_gameplay_after_dialog()
        game.level.dialogue_mode = False
        game.render()  # world, shader and HUD
        game.level.stop_enemy_spawning()

    def test_all_campaign_maps_load(self):
        pygame.display.init()
        pygame.display.set_mode((1, 1))

        paths = [Path(getattr(constant, f"L{i}_MAP")) for i in range(1, 7)]
        self.assertEqual(set(paths), set(Path(constant.MAP_PATH).glob("*.tmx")))
        for path in paths:
            with self.subTest(map=path.name):
                # PyTMX resolves external TSX files, reads tile images and decodes GIDs.
                tilemap = load_pygame(str(path))
                self.assertGreater(tilemap.width, 0)
                self.assertGreater(tilemap.height, 0)
                self.assertEqual(tilemap.tilewidth, config.TILE_SIZE)
                self.assertEqual(tilemap.tileheight, config.TILE_SIZE)
                ground = tilemap.get_layer_by_name(constant.GROUND_LAYER)
                self.assertTrue(any(ground.tiles()))
                tilemap.get_layer_by_name(constant.OBJECTS_LAYER)
                self.assertTrue(tilemap.get_layer_by_name(constant.COLLISIONS_LAYER))
                entities = tilemap.get_layer_by_name(constant.ENTITIES_LAYER)
                self.assertEqual(sum(obj.name == constant.PLAYER_ENTITY for obj in entities), 1)
                self.assertTrue(any(obj.name != constant.PLAYER_ENTITY for obj in entities))


if __name__ == "__main__":
    unittest.main()
