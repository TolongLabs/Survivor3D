"""
Contains camera implementation for the game.
"""

import pygame
import config


class Camera(pygame.sprite.Group):
    """
    Custom sprite group that handles camera offset and drawing order.

    Manages the camera view by calculating offsets and drawing sprites
    in the correct order based on their y-position for depth effect.
    """

    def __init__(self):
        """
        Initialize the camera with display surface and offset.
        """
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.Vector2()

    def draw(self, target_pos):
        """
        Draw all sprites with camera offset and proper sorting.

        @param target_pos: Position to center the camera on (usually player position)
        """
        # Calculate camera offset based on target position
        self.offset.x = -(target_pos[0] - config.WINDOW_WIDTH / 2)
        self.offset.y = -(target_pos[1] - config.WINDOW_HEIGHT / 2)

        # Separate ground sprites from object sprites for layered rendering
        ground_sprites = [sprite for sprite in self if hasattr(sprite, "ground")]
        object_sprites = [sprite for sprite in self if not hasattr(sprite, "ground")]

        # Draw sprites in layers, sorted by y-position
        for layer in [ground_sprites, object_sprites]:
            for sprite in sorted(layer, key=lambda sprite: sprite.rect.centery):
                self.display_surface.blit(
                    sprite.image, sprite.rect.topleft + self.offset
                )
