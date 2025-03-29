import pygame
import random
import math
import constant
import config


class ShaderManager:
    """
    Manages visual effects that can be applied to the game map.
    Simulates shader-like effects using surface manipulations.
    """

    def __init__(self, screen_size=(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)):
        """
        Initialize the shader manager with surfaces for various effects.

        @param screen_size: Dimensions of the game screen (width, height)
        """
        self.screen_width, self.screen_height = screen_size

        # Create surfaces for different effects
        self.create_shader_surfaces()

        # Current active effects
        self.active_effects = set()

        # Time-based effect variables
        self.time = 0

    def create_shader_surfaces(self):
        """
        Create surfaces for different shader effects.
        """
        # Base surface for all effects (transparent)
        self.shader_surfaces = {}

        # Vignette effect (darkened corners)
        vignette = pygame.Surface(
            (self.screen_width, self.screen_height), pygame.SRCALPHA
        )
        center = (self.screen_width // 2, self.screen_height // 2)
        max_radius = math.sqrt(center[0] ** 2 + center[1] ** 2)

        for y in range(self.screen_height):
            for x in range(self.screen_width):
                distance = math.sqrt((x - center[0]) ** 2 + (y - center[1]) ** 2)
                intensity = min(1.0, distance / max_radius)
                alpha = int(100 * intensity)  # Adjust 100 for vignette intensity
                vignette.set_at((x, y), (0, 0, 0, alpha))

        self.shader_surfaces["vignette"] = vignette

        # Color tint effect (colored overlay)
        tint_blue = pygame.Surface(
            (self.screen_width, self.screen_height), pygame.SRCALPHA
        )
        tint_blue.fill((0, 0, 50, 30))  # Blue tint with low alpha
        self.shader_surfaces["blue_tint"] = tint_blue

        tint_sepia = pygame.Surface(
            (self.screen_width, self.screen_height), pygame.SRCALPHA
        )
        tint_sepia.fill((40, 20, 0, 40))  # Sepia tint
        self.shader_surfaces["sepia"] = tint_sepia

        # Scanlines effect
        scanlines = pygame.Surface(
            (self.screen_width, self.screen_height), pygame.SRCALPHA
        )
        for y in range(0, self.screen_height, 4):  # Adjust 4 for scanline frequency
            pygame.draw.line(scanlines, (0, 0, 0, 30), (0, y), (self.screen_width, y))
        self.shader_surfaces["scanlines"] = scanlines

        # Noise texture (for dynamic effects)
        noise = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                # Change from white (255,255,255) to dark gray (50,50,50)
                # Also reduce alpha range from 0-20 to 0-10
                noise.set_at((x, y), (50, 50, 50, random.randint(0, 10)))
        self.shader_surfaces["noise"] = noise

    def activate_effect(self, effect_name):
        """
        Activate a specific shader effect.

        @param effect_name: Name of the effect to activate
        """
        if effect_name in self.shader_surfaces:
            self.active_effects.add(effect_name)
            return True
        return False

    def deactivate_effect(self, effect_name):
        """
        Deactivate a specific shader effect.

        @param effect_name: Name of the effect to deactivate
        """
        if effect_name in self.active_effects:
            self.active_effects.remove(effect_name)
            return True
        return False

    def toggle_effect(self, effect_name):
        """
        Toggle a specific shader effect on/off.

        @param effect_name: Name of the effect to toggle
        @return: True if effect is now active, False if inactive
        """
        if effect_name in self.active_effects:
            self.active_effects.remove(effect_name)
            return False
        else:
            self.activate_effect(effect_name)
            return True

    def update(self, dt):
        """
        Update dynamic shader effects.

        @param dt: Delta time for animations
        """
        self.time += dt

        # Example: Update dynamic noise if active
        if "dynamic_noise" in self.active_effects:
            noise = self.shader_surfaces["noise"]
            for y in range(0, self.screen_height, 10):
                for x in range(0, self.screen_width, 10):
                    alpha = random.randint(0, 20)
                    noise.set_at((x, y), (255, 255, 255, alpha))

    def apply_effects(self, surface):
        """
        Apply all active shader effects to the given surface.

        @param surface: Target surface to apply effects to
        """
        for effect in self.active_effects:
            if effect in self.shader_surfaces:
                # Change the blend mode from MULT to ADD for testing
                surface.blit(
                    self.shader_surfaces[effect],
                    (0, 0),
                    special_flags=pygame.BLEND_RGBA_ADD,
                )
