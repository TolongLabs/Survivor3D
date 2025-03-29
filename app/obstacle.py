"""
Contains obstacle sprite classes for the game.
"""

import pygame


class Sprite(pygame.sprite.Sprite):
    """
    Basic sprite class for background and non-interactive elements.

    Used for tiles and decorative elements that don't interact with the player.
    """

    def __init__(self, pos, surf, groups):
        """
        Initialize a basic sprite.

        @param pos: Position tuple (x, y)
        @param surf: Surface to use as sprite image
        @param groups: Sprite groups to add this sprite to
        """
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft=pos)
        self.ground = True


class CollisionSprite(pygame.sprite.Sprite):
    """
    Sprite with collision detection for walls and obstacles.

    Used for obstacles that block player and enemy movement.
    """

    def __init__(self, pos, surf, groups):
        """
        Initialize a collision sprite.

        @param pos: Position tuple (x, y)
        @param surf: Surface to use as sprite image
        @param groups: Sprite groups to add this sprite to
        """
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft=pos)
