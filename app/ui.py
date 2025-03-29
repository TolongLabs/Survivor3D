"""
User Interface elements for the game.
"""

import pygame
import math
import os
from os.path import join
import numpy as np
import constant
import config


def create_brightened_image(surface, brightness_factor=1.2):
    """
    Creates a brightened version of the input surface.

    @param surface: Surface to brighten
    @param brightness_factor: Factor to increase brightness
    @return: Brightened surface
    """
    brightened = surface.copy()
    pixel_array = pygame.surfarray.pixels3d(brightened)
    pixel_array[...] = (pixel_array * brightness_factor).clip(0, 255).astype(np.uint8)
    del pixel_array
    return brightened


def load_bar_images(folder_path, scale_factor=config.UI_SCALE_FACTOR, image_count=5):
    """
    Load bar images from a folder and scale them.

    @param folder_path: Path to the folder containing the bar images
    @param scale_factor: Factor to scale the images by
    @param image_count: Number of images to load
    @return: List of loaded and scaled images
    """
    images = []
    file_names = [
        f for f in os.listdir(folder_path) if f.endswith(constant.FILE_EXTENSION_PNG)
    ]
    file_names.sort(
        key=lambda name: int(name.split(".")[0]) if name.split(".")[0].isdigit() else 0
    )

    for i in range(image_count):
        img = pygame.image.load(join(folder_path, file_names[i])).convert_alpha()
        orig_width, orig_height = img.get_size()
        new_width = int(orig_width * scale_factor)
        new_height = int(orig_height * scale_factor)
        img = pygame.transform.scale(img, (new_width, new_height))
        images.append(img)

    return images


def draw_text(surface, text, position, font, color=constant.COLOR_WHITE):
    """
    Draw text on the screen.

    @param surface: Surface to draw on
    @param text: Text to display
    @param position: (x, y) position of the text
    @param font: Font to use
    @param color: Color of the text
    """
    text_surf = font.render(text, True, color)
    text_rect = text_surf.get_rect(topleft=position)
    surface.blit(text_surf, text_rect)


class Health:
    """
    UI element to display player health and shield using images.

    Displays health and shield bars with text indicators.
    """

    def __init__(self, player):
        """
        Initialize the health UI.

        @param player: Player object to track health/shield for
        """
        self.player = player

        # Font setup
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT), 32
        )

        # Load bar images
        self.health_bar_images = self.load_bar_images(constant.HEALTH_BAR_PATH)
        self.shield_bar_images = self.load_bar_images(constant.SHIELD_BAR_PATH)

        # Position for UI elements
        self.pos_x = config.UI_BAR_POSITION_X
        self.pos_y = config.UI_BAR_POSITION_Y

    def load_bar_images(self, folder_path):
        """
        Load bar images from a folder and scale them.

        @param folder_path: Path to the folder containing bar images
        @return: List of scaled bar images
        """
        images = []
        file_names = sorted(
            [
                f
                for f in os.listdir(folder_path)
                if f.endswith(constant.FILE_EXTENSION_PNG)
            ],
            key=lambda name: (
                int(name.split(".")[0]) if name.split(".")[0].isdigit() else 0
            ),
        )

        # Load and scale images
        for i in range(5):
            scale = config.UI_SCALE_FACTOR + 1
            img = pygame.image.load(join(folder_path, file_names[i])).convert_alpha()
            size = (int(img.get_width() * scale), int(img.get_height() * scale))
            images.append(pygame.transform.scale(img, size))

        return images

    def get_bar_image_index(self, current_value, max_value):
        """
        Calculate which bar image to use based on percentage.

        @param current_value: Current value (health or shield)
        @param max_value: Maximum possible value
        @return: Index for the bar image to use (0-4)
        """
        if max_value <= 0:
            return 0
        percentage = current_value / max_value
        index = math.floor(percentage * 5)
        return max(0, min(4, index))

    def draw_outlined_text(
        self,
        surface,
        text,
        position,
        color=constant.COLOR_WHITE,
        outline_color=constant.COLOR_BLACK,
        outline_thickness=config.OUTLINE_THICKNESS,
    ):
        """
        Draw text with an outline effect.

        @param surface: Surface to draw on
        @param text: Text to display
        @param position: Position tuple (x, y)
        @param color: Text color
        @param outline_color: Outline color
        @param outline_thickness: Thickness of the outline
        """
        text_surf = self.font.render(text, True, color)
        outline_surf = self.font.render(text, True, outline_color)

        # Draw outline
        for dx, dy in [
            (-outline_thickness, 0),
            (outline_thickness, 0),
            (0, -outline_thickness),
            (0, outline_thickness),
        ]:
            surface.blit(outline_surf, (position[0] + dx, position[1] + dy))

        # Draw main text
        surface.blit(text_surf, position)

    def update(self):
        """
        Update the health UI (placeholder for potential future functionality).
        """
        pass

    def draw(self, surface):
        """
        Draw the health/shield bars and text.

        @param surface: Surface to draw on
        """
        # Select appropriate bar images based on health/shield levels
        health_img = self.health_bar_images[
            self.get_bar_image_index(self.player.health, self.player.max_health)
        ]
        shield_img = self.shield_bar_images[
            self.get_bar_image_index(self.player.shield, self.player.max_shield)
        ]

        # Position and draw health bar and shield bar
        health_rect = health_img.get_rect(topleft=(self.pos_x, self.pos_y - 5))
        surface.blit(health_img, health_rect)
        shield_y = self.pos_y + health_rect.height
        shield_rect = shield_img.get_rect(topleft=(self.pos_x, shield_y - 5))
        surface.blit(shield_img, shield_rect)

        # Text for health and shield
        health_text = f"{int(self.player.health)}/{self.player.max_health}"
        shield_text = f"{int(self.player.shield)}/{self.player.max_shield}"

        # Position text centered on bars
        h_text_rect = self.font.render(
            health_text, True, constant.COLOR_WHITE
        ).get_rect(center=health_rect.center)
        s_text_rect = self.font.render(
            shield_text, True, constant.COLOR_WHITE
        ).get_rect(center=shield_rect.center)

        # Vertical position offset
        h_text_rect.y -= 5
        s_text_rect.y -= 5

        # Draw text with outline
        self.draw_outlined_text(surface, health_text, (h_text_rect.x, h_text_rect.y))
        self.draw_outlined_text(surface, shield_text, (s_text_rect.x, s_text_rect.y))


class Score:
    """
    Displays and manages the player's score.

    Shows score with icon in the bottom left corner.
    """

    def __init__(self):
        """
        Initialize the score display.
        """
        # Load and scale the score icon
        original_icon = pygame.image.load(constant.SCORE_ICON_PATH).convert_alpha()
        self.icon = pygame.transform.scale(
            original_icon, (config.SCORE_ICON_SIZE, config.SCORE_ICON_SIZE)
        )
        self.icon_rect = self.icon.get_rect()

        # Position at bottom left with padding
        self.padding = 20
        self.pos_x = self.padding + 7
        self.pos_y = config.WINDOW_HEIGHT - self.padding - 88

        # Set icon position
        self.icon_rect.topleft = (self.pos_x, self.pos_y)

        # Text setup
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT), 35
        )
        self.outline_thickness = config.OUTLINE_THICKNESS
        self.score = 0

    def increase(self, amount):
        """
        Increase the score by the specified amount.

        @param amount: Amount to add to the score
        """
        self.score += amount

    def reset(self):
        """
        Reset the score to zero.
        """
        self.score = 0

    def draw_outlined_text(
        self,
        surface,
        text,
        position,
        color=constant.COLOR_WHITE,
        outline_color=constant.COLOR_BLACK,
    ):
        """
        Draw text with outline effect.

        @param surface: Surface to draw on
        @param text: Text to display
        @param position: Position tuple (x, y)
        @param color: Text color
        @param outline_color: Outline color
        """
        text_surf = self.font.render(text, True, color)
        outline_surf = self.font.render(text, True, outline_color)

        for dx, dy in [
            (-self.outline_thickness, 0),
            (self.outline_thickness, 0),
            (0, -self.outline_thickness),
            (0, self.outline_thickness),
        ]:
            surface.blit(outline_surf, (position[0] + dx, position[1] + dy))

        surface.blit(text_surf, position)

    def draw(self, surface):
        """
        Draw the score icon and text.

        @param surface: Surface to draw on
        """
        # Draw the score icon
        surface.blit(self.icon, self.icon_rect)

        # Draw score text to the right of the icon
        score_text = f"{constant.UI_TEXT_SCORE}{self.score}"
        text_pos_x = self.icon_rect.right + 10
        text_pos_y = self.pos_y

        # Draw text with outline
        self.draw_outlined_text(surface, score_text, (text_pos_x, text_pos_y))


class PauseButton:
    """
    Displays a pause button that can be clicked to pause the game.

    Shows in the top right corner of the screen.
    """

    def __init__(self):
        """
        Initialize the pause button.
        """
        # Load original pause button image
        original_button = pygame.image.load(constant.PAUSE_BUTTON_PATH).convert_alpha()
        scale = config.UI_SCALE_FACTOR - 1
        new_width = int(original_button.get_width() * scale)
        new_height = int(original_button.get_height() * scale)
        self.button = pygame.transform.scale(original_button, (new_width, new_height))

        # Create hover effect version
        self.hover_button = create_brightened_image(
            self.button, brightness_factor=config.PAUSE_BUTTON_BRIGHTNESS
        )

        # Set initial image and rect
        self.image = self.button
        self.rect = self.image.get_rect(topright=(config.WINDOW_WIDTH - 30, 31.5))

        # Hover state
        self.is_hovered = False

    def update(self, mouse_pos):
        """
        Update button state based on mouse position.

        @param mouse_pos: Current mouse position
        """
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        self.image = self.hover_button if self.is_hovered else self.button

    def draw(self, surface):
        """
        Draw the pause button.

        @param surface: Surface to draw on
        """
        surface.blit(self.image, self.rect)

    def is_clicked(self, event):
        """
        Check if the button was clicked.

        @param event: Pygame event to check
        @return: True if button was clicked, False otherwise
        """
        if event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos):
            return True
        return False


class ShootKey:
    """
    Displays the Shoot key on the HUD.

    Visual indicator for mouse button.
    """

    def __init__(self):
        """
        Initialize the shoot key indicator.
        """
        # Load normal image
        original_image = pygame.image.load(constant.SHOOT_KEY_PATH).convert_alpha()

        # Scale image
        scale = config.UI_SCALE_FACTOR - 1.5
        new_width = int(original_image.get_width() * scale)
        new_height = int(original_image.get_height() * scale)
        self.image = pygame.transform.scale(original_image, (new_width, new_height))

        # Create brightened image for when key is pressed
        self.highlight_image = create_brightened_image(
            self.image, config.KEY_BRIGHTNESS
        )

        # Calculate position based on window size
        pos_x = config.WINDOW_WIDTH - new_width - 150 * scale
        pos_y = config.WINDOW_HEIGHT - new_height - 8 * scale
        self.rect = self.image.get_rect(topleft=(pos_x, pos_y))

    def draw(self, surface):
        """
        Draw the shoot key, highlighted if pressed.

        @param surface: Surface to draw on
        """
        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[0]:  # Left mouse button pressed
            surface.blit(self.highlight_image, self.rect)
        else:
            surface.blit(self.image, self.rect)


class WASDKeys:
    """
    Displays the WASD keys on the HUD.

    Visual indicators for movement keys.
    """

    def __init__(self):
        """
        Initialize the WASD key indicators.
        """
        # Scale factor for key size
        scale = config.UI_SCALE_FACTOR - 1.5

        # Load and scale normal images
        original_w = pygame.image.load(constant.W_KEY_PATH).convert_alpha()
        original_a = pygame.image.load(constant.A_KEY_PATH).convert_alpha()
        original_s = pygame.image.load(constant.S_KEY_PATH).convert_alpha()
        original_d = pygame.image.load(constant.D_KEY_PATH).convert_alpha()

        # Get base dimensions for scaling
        key_width = int(original_w.get_width() * scale)
        key_height = int(original_w.get_height() * scale)

        # Scale all images
        self.w_image = pygame.transform.scale(original_w, (key_width, key_height))
        self.a_image = pygame.transform.scale(original_a, (key_width, key_height))
        self.s_image = pygame.transform.scale(original_s, (key_width, key_height))
        self.d_image = pygame.transform.scale(original_d, (key_width, key_height))

        # Create highlighted versions of scaled images for when keys are pressed
        self.w_highlight = create_brightened_image(self.w_image, config.KEY_BRIGHTNESS)
        self.a_highlight = create_brightened_image(self.a_image, config.KEY_BRIGHTNESS)
        self.s_highlight = create_brightened_image(self.s_image, config.KEY_BRIGHTNESS)
        self.d_highlight = create_brightened_image(self.d_image, config.KEY_BRIGHTNESS)

        # Define positions based on screen size and scale factor
        gap = int(5 * scale)

        # Base position for S key (center key)
        s_left = (config.WINDOW_WIDTH - 10) - (key_width * 2) - (gap * 3)
        s_top = config.WINDOW_HEIGHT - key_height - (gap * 2)

        # Calculate positions for other keys relative to S
        self.w_rect = self.w_image.get_rect(topleft=(s_left, s_top - key_height - gap))
        self.a_rect = self.a_image.get_rect(topleft=(s_left - key_width - gap, s_top))
        self.s_rect = self.s_image.get_rect(topleft=(s_left, s_top))
        self.d_rect = self.d_image.get_rect(topleft=(s_left + key_width + gap, s_top))

    def draw(self, surface):
        """
        Draw the WASD keys, highlighting those that are pressed.

        @param surface: Surface to draw on
        """
        keys = pygame.key.get_pressed()

        # W key
        if keys[pygame.K_w]:
            surface.blit(self.w_highlight, self.w_rect)
        else:
            surface.blit(self.w_image, self.w_rect)

        # A key
        if keys[pygame.K_a]:
            surface.blit(self.a_highlight, self.a_rect)
        else:
            surface.blit(self.a_image, self.a_rect)

        # S key
        if keys[pygame.K_s]:
            surface.blit(self.s_highlight, self.s_rect)
        else:
            surface.blit(self.s_image, self.s_rect)

        # D key
        if keys[pygame.K_d]:
            surface.blit(self.d_highlight, self.d_rect)
        else:
            surface.blit(self.d_image, self.d_rect)


class MapTitle:
    """
    Displays the title of the current map at the top of the screen.

    Shows briefly when entering a new level.
    """

    def __init__(self):
        """
        Initialize the map title display.
        """
        # Animation properties
        self.visible = False
        self.alpha = 0
        self.fade_speed = 255 / (60 * 1)  # Full fade in/out over 1 second at 60 FPS
        self.display_time = 5  # Total seconds to display
        self.timer = 0
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT), 32
        )

        # Text outline parameters
        self.outline_thickness = config.OUTLINE_THICKNESS
        self.text_color = constant.COLOR_WHITE
        self.outline_color = constant.COLOR_BLACK

        # Position variables
        self.vertical_position = 75

    def draw_outlined_text(self, surface, text, position, color, outline_color):
        """
        Draw text with a black outline.

        @param surface: Surface to draw on
        @param text: Text to display
        @param position: Position tuple (x, y)
        @param color: Text color
        @param outline_color: Outline color
        @return: Rect of the drawn text
        """
        text_surf = self.font.render(text, True, color)
        outline_surf = self.font.render(text, True, outline_color)

        # Draw outline in 8 directions
        for dx, dy in [
            (-self.outline_thickness, 0),
            (self.outline_thickness, 0),
            (0, -self.outline_thickness),
            (0, self.outline_thickness),
            (-self.outline_thickness, -self.outline_thickness),
            (-self.outline_thickness, self.outline_thickness),
            (self.outline_thickness, -self.outline_thickness),
            (self.outline_thickness, self.outline_thickness),
        ]:
            surface.blit(outline_surf, (position[0] + dx, position[1] + dy))

        # Draw main text
        surface.blit(text_surf, position)
        return text_surf.get_rect(topleft=position)

    def show(self, map_name, frame_path):
        """
        Show the map title with specified name and frame.

        @param map_name: Name of the map to display
        @param frame_path: Path to the frame image to use
        """
        self.map_name = map_name

        # Load and scale frame
        scale = config.UI_SCALE_FACTOR + 0.5
        original_frame = pygame.image.load(frame_path).convert_alpha()
        original_width, original_height = original_frame.get_size()
        new_width = int(original_width * scale)
        new_height = int(original_height * scale)
        self.frame = pygame.transform.scale(original_frame, (new_width, new_height))

        # Pre-render text for sizing
        self.text_surf = self.font.render(map_name, True, self.text_color)

        # Center text within frame
        frame_rect = self.frame.get_rect()
        self.text_rect = self.text_surf.get_rect(center=frame_rect.center)

        # Start the animation
        self.visible = True
        self.alpha = 0
        self.timer = 0

    def update(self, dt):
        """
        Update the map title animation.

        @param dt: Delta time for frame-rate independent animation
        """
        if self.visible:
            # Update fade in/out based on timer
            if self.timer < 1:  # Fade in (first second)
                self.alpha += self.fade_speed * dt * 60
                if self.alpha > 255:
                    self.alpha = 255
            elif self.timer < 4:  # Full visible (3 seconds)
                self.alpha = 255
            elif self.timer < 5:  # Fade out (last second)
                self.alpha -= self.fade_speed * dt * 60
                if self.alpha < 0:
                    self.alpha = 0
                    self.visible = False
            else:
                self.visible = False

            # Increment timer
            self.timer += dt

    def draw(self, surface):
        """
        Draw the map title if visible.

        @param surface: Surface to draw on
        """
        if self.visible:
            # Create a copy of the frame to apply alpha
            frame_surf = self.frame.copy()

            # Offset text position
            text_pos = (self.text_rect.x, self.text_rect.y - 8)

            # Draw text onto frame
            self.draw_outlined_text(
                frame_surf, self.map_name, text_pos, self.text_color, self.outline_color
            )

            # Apply fade
            frame_surf.set_alpha(int(self.alpha))

            # Position and draw
            frame_rect = frame_surf.get_rect(
                center=(config.WINDOW_WIDTH // 2, self.vertical_position)
            )
            surface.blit(frame_surf, frame_rect)


class CurrentLevel:
    """
    Displays the current level number at the bottom left.
    """

    def __init__(self):
        """
        Initialize the current level display.
        """
        # Load and scale the map icon
        original_icon = pygame.image.load(constant.MAP_ICON_PATH).convert_alpha()
        self.icon = pygame.transform.scale(
            original_icon, (config.MAP_ICON_SIZE, config.MAP_ICON_SIZE)
        )
        self.icon_rect = self.icon.get_rect()

        # Position values
        self.padding = 20
        self.pos_x = self.padding + 8
        self.pos_y = config.WINDOW_HEIGHT - self.padding - 38

        # Text setup
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT), 35
        )
        self.outline_thickness = config.OUTLINE_THICKNESS
        self.map_label = ""

        # Set icon position
        self.icon_rect.topleft = (self.pos_x, self.pos_y)

    def show_map_level(self, map_label):
        """
        Set the map label to display.

        @param map_label: Level label to display
        """
        self.map_label = map_label

    def draw_outlined_text(
        self,
        surface,
        text,
        position,
        color=constant.COLOR_WHITE,
        outline_color=constant.COLOR_BLACK,
    ):
        """
        Draw text with outline effect.

        @param surface: Surface to draw on
        @param text: Text to display
        @param position: Position tuple (x, y)
        @param color: Text color
        @param outline_color: Outline color
        """
        text_surf = self.font.render(text, True, color)
        outline_surf = self.font.render(text, True, outline_color)

        # Draw outline
        for dx, dy in [
            (-self.outline_thickness, 0),
            (self.outline_thickness, 0),
            (0, -self.outline_thickness),
            (0, self.outline_thickness),
        ]:
            surface.blit(outline_surf, (position[0] + dx, position[1] + dy))

        # Draw text
        surface.blit(text_surf, position)

    def draw(self, surface):
        """
        Draw the current level indicator.

        @param surface: Surface to draw on
        """
        if not self.map_label:
            return

        # Draw the map icon
        surface.blit(self.icon, self.icon_rect)

        # Draw level text to the right of the icon
        text_pos_x = self.icon_rect.right + 10
        text_pos_y = self.pos_y

        self.draw_outlined_text(surface, self.map_label, (text_pos_x, text_pos_y))


class EnemyCount:
    """
    Displays the current enemy counter at the bottom left.

    Shows how many enemies remain in the level.
    """

    def __init__(self, total_enemies=0):
        """
        Initialize the enemy counter.

        @param total_enemies: Total number of enemies in the level
        """
        # Position values
        self.padding = 20
        self.pos_x = self.padding + 7
        self.pos_y = config.WINDOW_HEIGHT - self.padding - 138  # Above score

        # Load and scale the enemy icon
        original_icon = pygame.image.load(constant.ENEMY_ICON_PATH).convert_alpha()
        self.icon = pygame.transform.scale(
            original_icon, (config.ENEMY_ICON_SIZE, config.ENEMY_ICON_SIZE)
        )
        self.icon_rect = self.icon.get_rect(topleft=(self.pos_x, self.pos_y))

        # Text setup
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT), 35
        )
        self.outline_thickness = config.OUTLINE_THICKNESS
        self.total_enemies = total_enemies
        self.remaining_enemies = total_enemies

    def update(self, remaining_enemies, total_enemies=None):
        """
        Update enemy count information.

        @param remaining_enemies: Number of enemies remaining
        @param total_enemies: Update total if provided
        """
        self.remaining_enemies = remaining_enemies
        if total_enemies is not None:
            self.total_enemies = total_enemies

    def draw_outlined_text(
        self,
        surface,
        text,
        position,
        color=constant.COLOR_WHITE,
        outline_color=constant.COLOR_BLACK,
    ):
        """
        Draw text with outline effect.

        @param surface: Surface to draw on
        @param text: Text to display
        @param position: Position tuple (x, y)
        @param color: Text color
        @param outline_color: Outline color
        """
        text_surf = self.font.render(text, True, color)
        outline_surf = self.font.render(text, True, outline_color)

        # Draw outline first in 8 directions
        for dx, dy in [
            (-self.outline_thickness, 0),
            (self.outline_thickness, 0),
            (0, -self.outline_thickness),
            (0, self.outline_thickness),
            (-self.outline_thickness, -self.outline_thickness),
            (-self.outline_thickness, self.outline_thickness),
            (self.outline_thickness, -self.outline_thickness),
            (self.outline_thickness, self.outline_thickness),
        ]:
            surface.blit(outline_surf, (position[0] + dx, position[1] + dy))

        # Then draw the main text on top
        surface.blit(text_surf, position)

    def draw(self, surface):
        """
        Draw the enemy count with icon and text.

        @param surface: Surface to draw on
        """
        # Draw the enemy icon
        surface.blit(self.icon, self.icon_rect)

        # Draw enemy count text to the right of the icon
        enemy_text = f"{constant.UI_TEXT_ENEMY_COUNT}{self.remaining_enemies}/{self.total_enemies}"
        text_pos_x = self.icon_rect.right + 10
        text_pos_y = self.pos_y

        # Draw text with outline
        self.draw_outlined_text(
            surface,
            enemy_text,
            (text_pos_x, text_pos_y),
            color=constant.COLOR_WHITE,
            outline_color=constant.COLOR_BLACK,
        )


class WeaponsIndicator:
    """
    Displays a vertical list of weapons on the right side of the screen.
    Features smooth slide-in and slide-out animations.
    """

    def __init__(self, weapon_manager):
        """
        Initialize the weapons indicator.

        @param weapon_manager: WeaponManager instance to track the current weapon
        """
        self.weapon_manager = weapon_manager
        self.weapons = [
            {
                "name": constant.WEAPON_REVOLVER,
                "path": constant.REVOLVER_PATH,
                "key": 1,
                "scale": config.REVOLVER_SCALE,
            },
            {
                "name": constant.WEAPON_M1911,
                "path": constant.M1911_PATH,
                "key": 2,
                "scale": config.M1911_SCALE,
            },
            {
                "name": constant.WEAPON_SCARL,
                "path": constant.SCARL_PATH,
                "key": 3,
                "scale": config.SCARL_SCALE,
            },
            {
                "name": constant.WEAPON_AK47,
                "path": constant.AK47_PATH,
                "key": 4,
                "scale": config.AK47_SCALE,
            },
            {
                "name": constant.WEAPON_REMINGTON,
                "path": constant.REMINGTON_PATH,
                "key": 5,
                "scale": config.REMINGTON_SCALE,
            },
            {
                "name": constant.WEAPON_RPG,
                "path": constant.RPG_PATH,
                "key": 6,
                "scale": config.RPG_SCALE,
            },
            {
                "name": constant.WEAPON_M32,
                "path": constant.M32_PATH,
                "key": 7,
                "scale": config.M32_SCALE,
            },
        ]

        # Animation states
        self.STATE_HIDDEN = 0
        self.STATE_SLIDING_IN = 1
        self.STATE_VISIBLE = 2
        self.STATE_SLIDING_OUT = 3
        self.current_state = self.STATE_HIDDEN

        # Position values
        self.target_x = config.WINDOW_WIDTH - 10
        self.off_screen_x = config.WINDOW_WIDTH + 100
        self.current_x = self.off_screen_x
        self.position_y = (
            (config.WINDOW_HEIGHT // 2) - (len(self.weapons) * 50) // 2 - 50
        )

        # Animation settings
        self.slide_speed = 500
        self.display_duration = 3000
        self.display_timer = 0

        # Spacing between weapons
        self.spacing = 60

        # Scale multiplier for selected weapons
        self.selected_scale_multiplier = 1.25

        # Brightness factors
        self.normal_brightness = 0.7
        self.selected_brightness = 1.3

        # Load weapon images
        self.weapon_images = {}
        self.highlighted_images = {}
        self.load_weapon_images()

        # Font for key indicators
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT), 20
        )

        # Track weapon changes
        self.previous_weapon = None

    def load_weapon_images(self):
        """
        Load and scale all weapon images using the weapon's defined scale.
        Apply darkness to non-selected weapons and brightness to selected.
        """
        for weapon in self.weapons:
            # Load original weapon image
            original_img = pygame.image.load(
                join(weapon["path"], "weapon.png")
            ).convert_alpha()

            # Get the weapon's defined scale from config
            weapon_scale = weapon["scale"] * 0.7

            # Create normal sized version (darker)
            normal_width = int(original_img.get_width() * weapon_scale)
            normal_height = int(original_img.get_height() * weapon_scale)
            normal_img = pygame.transform.scale(
                original_img, (normal_width, normal_height)
            )
            darkened_img = create_brightened_image(normal_img, self.normal_brightness)
            self.weapon_images[weapon["name"]] = darkened_img

            # Create larger, brighter version for selected weapon
            selected_scale = weapon_scale * self.selected_scale_multiplier
            selected_width = int(original_img.get_width() * selected_scale)
            selected_height = int(original_img.get_height() * selected_scale)
            larger_img = pygame.transform.scale(
                original_img, (selected_width, selected_height)
            )
            brightened_img = create_brightened_image(
                larger_img, self.selected_brightness
            )
            self.highlighted_images[weapon["name"]] = brightened_img

    def show(self):
        """
        Start the slide-in animation.
        """
        if self.current_state == self.STATE_SLIDING_OUT:
            # If we're in the middle of sliding out, reverse direction
            self.current_state = self.STATE_SLIDING_IN
        elif self.current_state == self.STATE_HIDDEN:
            # If hidden, start sliding in
            self.current_state = self.STATE_SLIDING_IN
            self.current_x = self.off_screen_x
        elif self.current_state == self.STATE_VISIBLE:
            # If already visible, reset the timer
            self.display_timer = pygame.time.get_ticks()

    def update(self, dt):
        """
        Update animation state and position.

        @param dt: Delta time for frame-rate independent animation
        """
        # Check for weapon change
        current_weapon = (
            self.weapon_manager.current_weapon.name
            if self.weapon_manager.current_weapon
            else None
        )
        if current_weapon != self.previous_weapon:
            self.show()  # Show the indicator when weapon changes
            self.previous_weapon = current_weapon

        # Handle animation states
        if self.current_state == self.STATE_SLIDING_IN:
            # Slide in animation
            self.current_x -= self.slide_speed * dt
            if self.current_x <= self.target_x:
                self.current_x = self.target_x
                self.current_state = self.STATE_VISIBLE
                self.display_timer = pygame.time.get_ticks()

        elif self.current_state == self.STATE_VISIBLE:
            # Check if display duration has expired
            if pygame.time.get_ticks() - self.display_timer >= self.display_duration:
                self.current_state = self.STATE_SLIDING_OUT

        elif self.current_state == self.STATE_SLIDING_OUT:
            # Slide out animation
            self.current_x += self.slide_speed * dt
            if self.current_x >= self.off_screen_x:
                self.current_x = self.off_screen_x
                self.current_state = self.STATE_HIDDEN

    def draw_key_indicator(self, surface, key, position):
        """
        Draw the key number for a weapon.

        @param surface: Surface to draw on
        @param key: Key number to display
        @param position: Position tuple (x, y)
        """
        text_surf = self.font.render(str(key), True, constant.COLOR_WHITE)
        text_outline = self.font.render(str(key), True, constant.COLOR_BLACK)

        # Draw outline
        for dx, dy in [
            (-config.OUTLINE_THICKNESS, 0),
            (config.OUTLINE_THICKNESS, 0),
            (0, -config.OUTLINE_THICKNESS),
            (0, config.OUTLINE_THICKNESS),
        ]:
            surface.blit(text_outline, (position[0] + dx, position[1] + dy))

        # Draw text
        surface.blit(text_surf, position)

    def draw(self, surface):
        """
        Draw the weapons indicator on the screen, accounting for animation position.

        @param surface: Surface to draw on
        """
        # Skip drawing if completely hidden
        if self.current_state == self.STATE_HIDDEN:
            return

        current_weapon = (
            self.weapon_manager.current_weapon.name
            if self.weapon_manager.current_weapon
            else None
        )

        for i, weapon in enumerate(self.weapons):
            # Determine if this is the selected weapon
            is_selected = weapon["name"] == current_weapon

            # Choose appropriate image
            img = (
                self.highlighted_images[weapon["name"]]
                if is_selected
                else self.weapon_images[weapon["name"]]
            )

            # Calculate position with current animation offset
            pos_y = self.position_y + i * self.spacing
            pos_x = self.current_x - img.get_width()

            # Draw the weapon
            surface.blit(img, (pos_x, pos_y))

            # Draw key number on top of the left side of the weapon
            key_pos = (pos_x + 5, pos_y - 15)
            self.draw_key_indicator(surface, weapon["key"], key_pos)


class LoadingScreen:
    """
    Displays a skippable loading screen with a timer.
    """

    def __init__(self, duration=5000, message=constant.UI_TEXT_LOADING):
        """
        Initialize the loading screen.

        @param duration: Duration in milliseconds before the screen closes
        @param message: Text to display on the loading screen
        """
        # Font and text
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.PIXELLARI_FONT),
            config.LOADING_FONT_SIZE,
        )
        self.text = self.font.render(message, True, constant.COLOR_WHITE)
        self.text_rect = self.text.get_rect(
            bottomright=(config.WINDOW_WIDTH - 10, config.WINDOW_HEIGHT - 10)
        )

        # Timer setup
        self.timer_event = pygame.USEREVENT + 1
        pygame.time.set_timer(self.timer_event, duration)
        self.active = True

    def update(self):
        """
        Check for skip input or timer expiration.

        @return: True if the screen should remain active, False if it should end
        """
        for event in pygame.event.get():
            if event.type == self.timer_event:
                self.active = False
                pygame.time.set_timer(self.timer_event, 0)  # Stop the timer
            elif event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.active = False
                pygame.time.set_timer(self.timer_event, 0)  # Stop the timer
            elif event.type == pygame.QUIT:
                pygame.quit()
                exit()

        return self.active

    def draw(self, surface):
        """
        Draw the loading screen with text.

        @param surface: Surface to draw on
        """
        # Fill screen with black background
        surface.fill(constant.COLOR_BLACK)

        # Draw loading text
        surface.blit(self.text, self.text_rect)


class TitleScreen:
    """
    Displays the game title screen with animated background and menu buttons.
    """

    def __init__(self):
        """
        Initialize the title screen.
        """
        # Load background frames
        self.frames = self.load_background_frames()
        self.frame_index = 0
        self.animation_speed = 10

        # Load fonts
        self.fonts = {
            "title": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.PIXELOUT_FONT),
                config.TITLE_FONT_SIZE,
            ),
            "button": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT),
                config.BUTTON_FONT_SIZE,
            ),
        }

        # Title text
        self.title = "Survivor"
        self.title_text = self.fonts["title"].render(
            self.title, True, constant.COLOR_WHITE
        )
        self.title_outline = self.fonts["title"].render(
            self.title, True, constant.COLOR_BLACK
        )
        self.title_rect = self.title_text.get_rect(
            center=(config.WINDOW_WIDTH // 2, 180)
        )

        # Define buttons
        button_texts = [
            constant.UI_TEXT_PLAY,
            constant.UI_TEXT_SETTINGS,
            constant.UI_TEXT_EXIT,
        ]
        button_actions = ["play", "settings", "exit"]
        button_y = 300
        button_spacing = config.BUTTON_SPACING

        self.buttons = []
        for i, (text, action) in enumerate(zip(button_texts, button_actions)):
            self.buttons.append(
                {
                    "text": text,
                    "rect": pygame.Rect(
                        540,
                        button_y + (i * button_spacing),
                        config.BUTTON_WIDTH,
                        config.BUTTON_HEIGHT,
                    ),
                    "action": action,
                }
            )

    def load_background_frames(self):
        """
        Load all background animation frames.

        @return: List of background animation frames
        """
        frames = []
        folder = join(constant.IMAGES_FOLDER, "backgrounds", "title_screen")
        for i in range(256):
            frame = pygame.image.load(join(folder, f"frame_{i}.png")).convert()
            frames.append(
                pygame.transform.scale(
                    frame, (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
                )
            )
        return frames

    def draw_outlined_text(
        self,
        surface,
        text,
        font_key,
        pos,
        color=constant.COLOR_WHITE,
        outline_color=constant.COLOR_BLACK,
        outline_thickness=config.OUTLINE_THICKNESS,
    ):
        """
        Draw text with outline effect.

        @param surface: Surface to draw on
        @param text: Text to display
        @param font_key: Key for font in self.fonts dictionary
        @param pos: Position (x, y) to draw the text
        @param color: Text color
        @param outline_color: Outline color
        @param outline_thickness: Thickness of the outline
        """
        font = self.fonts[font_key]
        text_surf = font.render(text, True, color)
        outline_surf = font.render(text, True, outline_color)

        # Draw outline
        for dx, dy in [
            (-outline_thickness, 0),
            (outline_thickness, 0),
            (0, -outline_thickness),
            (0, outline_thickness),
            (-outline_thickness, -outline_thickness),
            (-outline_thickness, outline_thickness),
            (outline_thickness, -outline_thickness),
            (outline_thickness, outline_thickness),
        ]:
            surface.blit(outline_surf, (pos[0] + dx, pos[1] + dy))

        # Draw main text
        surface.blit(text_surf, pos)

    def update(self, dt):
        """
        Update the background animation and check for button clicks.

        @param dt: Delta time for frame-rate independent animation
        @return: The action string if a button is clicked, None otherwise
        """
        # Animate background
        self.frame_index += self.animation_speed * dt
        if self.frame_index >= len(self.frames):
            self.frame_index = 0

        # Check button clicks
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            if event.type == pygame.MOUSEBUTTONDOWN:
                for btn in self.buttons:
                    if btn["rect"].collidepoint(event.pos):
                        return btn["action"]
        return None

    def draw(self, surface):
        """
        Draw the title screen.

        @param surface: Surface to draw on
        """
        # Draw background
        surface.blit(self.frames[int(self.frame_index)], (0, 0))

        # Draw title with outline
        title_pos = (self.title_rect.x, self.title_rect.y)
        self.draw_outlined_text(
            surface, self.title, "title", title_pos, outline_thickness=0
        )

        # Draw buttons
        for btn in self.buttons:
            # Draw button background
            pygame.draw.rect(surface, constant.COLOR_DARK_GRAY, btn["rect"])

            # Draw button text
            text_surf = self.fonts["button"].render(
                btn["text"], True, constant.COLOR_WHITE
            )
            text_rect = text_surf.get_rect(center=btn["rect"].center)
            self.draw_outlined_text(
                surface,
                btn["text"],
                "button",
                (text_rect.x, text_rect.y),
                outline_thickness=config.OUTLINE_THICKNESS,
            )


class DeathScreen:
    """
    Displays a death screen with tip, score and restart buttons.
    """

    def __init__(self, score):
        """
        Initialize the death screen.

        @param score: Player's score to display
        """
        # Load fonts
        self.fonts = {
            "death": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.PIXELOUT_FONT),
                config.DEATH_FONT_SIZE,
            ),
            "tip": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.PIXELLARI_FONT),
                config.TIP_FONT_SIZE,
            ),
            "score": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT),
                config.SCORE_FONT_SIZE,
            ),
            "button": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT),
                config.BUTTON_FONT_SIZE,
            ),
        }

        # Death message
        self.death_message = constant.UI_TEXT_YOU_DIED
        self.death_surf = self.fonts["death"].render(
            self.death_message, True, constant.COLOR_WHITE
        )
        self.death_rect = self.death_surf.get_rect(
            midtop=(config.WINDOW_WIDTH // 2, 180)
        )

        # Random tip
        import random

        self.current_tip = random.choice(constant.TIPS)
        self.tip_surf = self.fonts["tip"].render(
            self.current_tip, True, constant.COLOR_RED
        )
        self.tip_rect = self.tip_surf.get_rect(
            midtop=(config.WINDOW_WIDTH // 2, self.death_rect.bottom + 20)
        )

        # Score message
        self.score_value = score
        self.score_message = f"{constant.UI_TEXT_SCORE}{self.score_value}"
        self.score_surf = self.fonts["score"].render(
            self.score_message, True, constant.COLOR_WHITE
        )
        self.score_rect = self.score_surf.get_rect(
            midtop=(config.WINDOW_WIDTH // 2, self.tip_rect.bottom + 20)
        )

        # Button setup
        button_y = self.score_rect.bottom + 40
        self.buttons = [
            {
                "text": constant.UI_TEXT_RESPAWN,
                "rect": pygame.Rect(
                    (config.WINDOW_WIDTH - 420) // 2,
                    button_y,
                    config.BUTTON_WIDTH,
                    config.BUTTON_HEIGHT,
                ),
                "action": "continue",
            },
            {
                "text": constant.UI_TEXT_QUIT,
                "rect": pygame.Rect(
                    (config.WINDOW_WIDTH - 420) // 2 + 220,
                    button_y,
                    config.BUTTON_WIDTH,
                    config.BUTTON_HEIGHT,
                ),
                "action": "menu",
            },
        ]

        # Vignette effect
        self.vignette = pygame.Surface((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        self.vignette.fill(constant.COLOR_BLACK)
        self.vignette.set_alpha(150)  # Vignette thickness

    def draw_outline_text(
        self,
        surface,
        text,
        font_key,
        pos,
        color=constant.COLOR_WHITE,
        outline_thickness=config.OUTLINE_THICKNESS,
    ):
        """
        Draw text with a black outline.

        @param surface: Surface to draw on
        @param text: Text to display
        @param font_key: Key for font in self.fonts dictionary
        @param pos: Position (x, y) to draw the text
        @param color: Text color
        @param outline_thickness: Thickness of the outline
        """
        font = self.fonts[font_key]
        outline_surf = font.render(text, True, constant.COLOR_BLACK)
        text_surf = font.render(text, True, color)

        # Draw outline
        for dx, dy in [
            (-outline_thickness, 0),
            (outline_thickness, 0),
            (0, -outline_thickness),
            (0, outline_thickness),
        ]:
            surface.blit(outline_surf, (pos[0] + dx, pos[1] + dy))

        # Draw text
        surface.blit(text_surf, pos)

    def draw(self, surface):
        """
        Draw the death screen.

        @param surface: Surface to draw on
        """
        # Fill the background with dark gray
        surface.fill(constant.COLOR_DARK_GRAY)

        # Draw the vignette effect
        surface.blit(self.vignette, (0, 0))

        # Draw death message
        surface.blit(self.death_surf, self.death_rect)

        # Draw tip and score messages - use the center position
        self.draw_outline_text(
            surface,
            self.current_tip,
            "tip",
            (self.tip_rect.centerx - self.tip_surf.get_width() // 2, self.tip_rect.y),
            constant.COLOR_RED,
            outline_thickness=config.OUTLINE_THICKNESS,
        )
        self.draw_outline_text(
            surface,
            self.score_message,
            "score",
            (
                self.score_rect.centerx - self.score_surf.get_width() // 2,
                self.score_rect.y,
            ),
            outline_thickness=config.OUTLINE_THICKNESS,
        )

        # Draw buttons and button text
        for button in self.buttons:
            pygame.draw.rect(surface, constant.COLOR_MEDIUM_GRAY, button["rect"])
            text_rect = (
                self.fonts["button"]
                .render(button["text"], True, constant.COLOR_WHITE)
                .get_rect(center=button["rect"].center)
            )
            self.draw_outline_text(
                surface,
                button["text"],
                "button",
                (text_rect.x, text_rect.y),
                outline_thickness=config.OUTLINE_THICKNESS,
            )

    def handle_event(self, event):
        """
        Handle button clicks on the death screen.

        @param event: Pygame event to process
        @return: Button action if clicked, None otherwise
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button in self.buttons:
                if button["rect"].collidepoint(event.pos):
                    return button["action"]
        return None


class ScoreScreen:
    """
    Displays the final score screen after level completion.
    """

    def __init__(self, score, is_last_level=False):
        """
        Initialize the score screen.

        @param score: Player's score to display
        @param is_last_level: True if this is the final level
        """
        # Load fonts
        self.fonts = {
            "title": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.PIXELOUT_FONT), 100
            ),
            "tip": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.PIXELLARI_FONT),
                config.TIP_FONT_SIZE,
            ),
            "score": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT),
                config.SCORE_FONT_SIZE,
            ),
            "button": pygame.font.Font(
                join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT),
                config.BUTTON_FONT_SIZE,
            ),
        }

        # Title
        self.title = constant.UI_TEXT_MISSION_COMPLETE
        self.title_surf = self.fonts["title"].render(
            self.title, True, constant.COLOR_WHITE
        )
        self.title_rect = self.title_surf.get_rect(
            midtop=(config.WINDOW_WIDTH // 2, 180)
        )

        # Score message
        self.score_value = score
        self.score_message = f"{constant.UI_TEXT_SCORE}{self.score_value}"
        self.score_surf = self.fonts["score"].render(
            self.score_message, True, constant.COLOR_WHITE
        )
        self.score_rect = self.score_surf.get_rect(
            midtop=(config.WINDOW_WIDTH // 2, self.title_rect.bottom + 20)
        )

        # Random hint
        import random

        self.hint_text = random.choice(constant.HINTS)
        self.hint_surf = self.fonts["tip"].render(
            self.hint_text, True, constant.COLOR_PURPLE
        )
        self.hint_rect = self.hint_surf.get_rect(
            midtop=(config.WINDOW_WIDTH // 2, self.score_rect.bottom + 20)
        )

        # Button setup
        button_y = self.hint_rect.bottom + 40
        if is_last_level:
            self.buttons = [
                {
                    "text": constant.UI_TEXT_CONTINUE,
                    "rect": pygame.Rect(
                        (config.WINDOW_WIDTH - config.BUTTON_WIDTH) // 2,
                        button_y,
                        config.BUTTON_WIDTH,
                        config.BUTTON_HEIGHT,
                    ),
                    "action": "ending",
                }
            ]
        else:
            self.buttons = [
                {
                    "text": constant.UI_TEXT_CONTINUE,
                    "rect": pygame.Rect(
                        (config.WINDOW_WIDTH - 420) // 2,
                        button_y,
                        config.BUTTON_WIDTH,
                        config.BUTTON_HEIGHT,
                    ),
                    "action": "next",
                },
                {
                    "text": constant.UI_TEXT_QUIT,
                    "rect": pygame.Rect(
                        (config.WINDOW_WIDTH - 420) // 2 + 220,
                        button_y,
                        config.BUTTON_WIDTH,
                        config.BUTTON_HEIGHT,
                    ),
                    "action": "menu",
                },
            ]

        # Add vignette effect
        self.vignette = pygame.Surface((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        self.vignette.fill(constant.COLOR_BLACK)
        self.vignette.set_alpha(150)

    def draw_outline_text(
        self,
        surface,
        text,
        font_key,
        pos,
        color=constant.COLOR_WHITE,
        outline_thickness=config.OUTLINE_THICKNESS,
    ):
        """
        Draw text with a black outline.

        @param surface: Surface to draw on
        @param text: Text to display
        @param font_key: Key for font in self.fonts dictionary
        @param pos: Position (x, y) to draw the text
        @param color: Text color
        @param outline_thickness: Thickness of the outline
        """
        font = self.fonts[font_key]
        outline_surf = font.render(text, True, constant.COLOR_BLACK)
        text_surf = font.render(text, True, color)

        # Draw outline
        for dx, dy in [
            (-outline_thickness, 0),
            (outline_thickness, 0),
            (0, -outline_thickness),
            (0, outline_thickness),
        ]:
            surface.blit(outline_surf, (pos[0] + dx, pos[1] + dy))

        # Draw text
        surface.blit(text_surf, pos)

    def draw(self, surface):
        """
        Draw the score screen.

        @param surface: Surface to draw on
        """
        # Fill the background with dark gray
        surface.fill(constant.COLOR_DARK_GRAY)

        # Apply vignette effect
        surface.blit(self.vignette, (0, 0))

        # Draw title, score and hint
        surface.blit(self.title_surf, self.title_rect)

        # Draw outline text
        self.draw_outline_text(
            surface,
            self.hint_text,
            "tip",
            (
                self.hint_rect.centerx - self.hint_surf.get_width() // 2,
                self.hint_rect.y,
            ),
            constant.COLOR_PURPLE,
            outline_thickness=config.OUTLINE_THICKNESS,
        )
        self.draw_outline_text(
            surface,
            self.score_message,
            "score",
            (
                self.score_rect.centerx - self.score_surf.get_width() // 2,
                self.score_rect.y,
            ),
            outline_thickness=config.OUTLINE_THICKNESS,
        )

        # Draw buttons
        for button in self.buttons:
            pygame.draw.rect(surface, constant.COLOR_MEDIUM_GRAY, button["rect"])
            text_rect = (
                self.fonts["button"]
                .render(button["text"], True, constant.COLOR_WHITE)
                .get_rect(center=button["rect"].center)
            )
            self.draw_outline_text(
                surface,
                button["text"],
                "button",
                (text_rect.x, text_rect.y),
                outline_thickness=config.OUTLINE_THICKNESS,
            )

    def handle_event(self, event):
        """
        Handle button clicks on the score screen.

        @param event: Pygame event to process
        @return: Button action if clicked, None otherwise
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button in self.buttons:
                if button["rect"].collidepoint(event.pos):
                    return button["action"]
        return None


class PauseScreen:
    """
    Displays a pause menu with interactive buttons and text.
    """

    def __init__(self, game):
        """
        Initialize the pause screen.

        @param game: Game reference for accessing score
        """
        # Reference to Game instance for score access
        self.game = game

        # Load pause frame
        original_frame = pygame.image.load(constant.PAUSE_FRAME_PATH).convert_alpha()
        scale = config.UI_SCALE_FACTOR + 1
        original_width, original_height = original_frame.get_size()
        new_width = int(original_width * scale)
        new_height = int(original_height * scale)
        self.frame = pygame.transform.scale(original_frame, (new_width, new_height))
        self.frame_rect = self.frame.get_rect(
            center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2)
        )

        # Semi-transparent overlay
        self.overlay = pygame.Surface(
            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT), pygame.SRCALPHA
        )
        self.overlay.fill((0, 0, 0, config.OVERLAY_ALPHA))

        # Load fonts
        self.paused_font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.PIXELOUT_FONT), 90
        )
        self.score_font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.THALEAH_FAT_FONT),
            config.SCORE_FONT_SIZE,
        )

        # Pause title text
        self.paused_text = constant.UI_TEXT_PAUSED
        self.paused_surf = self.paused_font.render(
            self.paused_text, True, constant.COLOR_WHITE
        )
        self.paused_outline_surf = self.paused_font.render(
            self.paused_text, True, constant.COLOR_BLACK
        )
        self.paused_rect = self.paused_surf.get_rect(
            center=(self.frame_rect.centerx, self.frame_rect.centery - 100)
        )

        # Score text
        self.score_surf = None
        self.score_outline_surf = None
        self.update_score_text()
        self.score_rect = self.score_surf.get_rect(
            center=(self.frame_rect.centerx, self.frame_rect.centery - 40)
        )

        # Outline thickness
        self.paused_thickness = 0
        self.outline_thickness = config.OUTLINE_THICKNESS

        # Define button layout
        button_y = self.frame_rect.top + 95.4 * scale
        button_spacing = 59.8 * scale
        self.buttons = [
            {
                "name": "settings",
                "image_path": join(constant.HUD_PATH, "settings.png"),
                "position": (self.frame_rect.centerx - button_spacing, button_y - 3),
                "action": "settings",
            },
            {
                "name": "resume",
                "image_path": join(constant.HUD_PATH, "resume.png"),
                "position": (self.frame_rect.centerx, button_y),
                "action": "resume",
            },
            {
                "name": "quit",
                "image_path": join(constant.HUD_PATH, "quit.png"),
                "position": (self.frame_rect.centerx + button_spacing, button_y - 3),
                "action": "quit",
            },
        ]

        # Load button images
        for button in self.buttons:
            original = pygame.image.load(button["image_path"]).convert_alpha()
            btn_scale = scale * 0.9
            btn_width = int(original.get_width() * btn_scale)
            btn_height = int(original.get_height() * btn_scale)
            scaled_img = pygame.transform.scale(original, (btn_width, btn_height))
            button["image"] = scaled_img
            button["rect"] = scaled_img.get_rect(center=button["position"])
            button["hover_image"] = create_brightened_image(
                scaled_img, brightness_factor=config.PAUSE_BUTTON_BRIGHTNESS
            )
            button["is_hovered"] = False

    def update_score_text(self):
        """
        Update the score text surface and rect based on current game score.
        """
        score_text = f"{constant.UI_TEXT_SCORE}{self.game.score.score}"
        self.score_surf = self.score_font.render(score_text, True, constant.COLOR_WHITE)
        self.score_outline_surf = self.score_font.render(
            score_text, True, constant.COLOR_BLACK
        )
        self.score_rect = self.score_surf.get_rect(
            center=(self.frame_rect.centerx, self.paused_rect.bottom + 30)
        )

    def draw_outlined_text(self, surface, text_surf, outline_surf, rect, thickness):
        """
        Draw text with outline effect.

        @param surface: Surface to draw on
        @param text_surf: Text surface
        @param outline_surf: Outline surface
        @param rect: Rect for positioning
        @param thickness: Outline thickness
        """
        for dx, dy in [
            (-thickness, 0),
            (thickness, 0),
            (0, -thickness),
            (0, thickness),
            (-thickness, -thickness),
            (-thickness, thickness),
            (thickness, -thickness),
            (thickness, thickness),
        ]:
            surface.blit(outline_surf, (rect.x + dx, rect.y + dy))
        surface.blit(text_surf, rect)

    def update(self, mouse_pos):
        """
        Update button hover states.

        @param mouse_pos: Current mouse position
        """
        for button in self.buttons:
            button["is_hovered"] = button["rect"].collidepoint(mouse_pos)

    def draw(self, surface):
        """
        Draw the pause screen.

        @param surface: Surface to draw on
        """
        # Update score text
        self.update_score_text()

        # Draw semi-transparent overlay
        surface.blit(self.overlay, (0, 0))

        # Draw the frame
        surface.blit(self.frame, self.frame_rect)

        # Draw pause title with outline
        self.draw_outlined_text(
            surface,
            self.paused_surf,
            self.paused_outline_surf,
            self.paused_rect,
            self.paused_thickness,
        )

        # Draw score text with outline
        self.draw_outlined_text(
            surface,
            self.score_surf,
            self.score_outline_surf,
            self.score_rect,
            self.outline_thickness,
        )

        # Draw each button
        for button in self.buttons:
            image = button["hover_image"] if button["is_hovered"] else button["image"]
            surface.blit(image, button["rect"])

    def handle_event(self, event):
        """
        Handle mouse events for the pause screen.

        @param event: Pygame event to process
        @return: Button action if clicked, None otherwise
        """
        if event.type == pygame.MOUSEMOTION:
            self.update(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button["rect"].collidepoint(event.pos):
                    return button["action"]
        return None


class EndingScene:
    """
    Displays the ending scene with animated background images and dialogue text.
    """

    def __init__(self, game):
        """
        Initialize the ending scene.

        @param game: Reference to the Game object
        """
        self.game = game

        # Load background frames
        self.frames = []
        for i in range(5):
            frame = pygame.image.load(
                f"{constant.IMAGES_FOLDER}/backgrounds/ending_screen/frame_{i}.png"
            ).convert()
            frame = pygame.transform.scale(
                frame, (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
            )
            self.frames.append(frame)

        # Dialogue setup
        self.dialogue_lines = constant.ENDING_DIALOGUE
        self.current_line = 0
        self.display_text = ""
        self.target_text = self.dialogue_lines[0]
        self.char_index = 0
        self.type_speed = 50  # milliseconds per character
        self.last_char_time = 0
        self.line_complete = False

        # Font setup
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.PIXELLARI_FONT), 32
        )

        # Transition setup
        self.frame_index = 0
        self.fade_alpha = 0
        self.fade_speed = 1  # Lower values for slower fades
        self.fading_in = True
        self.fading_out = False

        # Sound effects
        self.typing_sound = pygame.mixer.Sound(constant.NEXT_DIALOGUE)
        self.typing_sound.set_volume(config.DIALOGUE_SOUND_VOLUME * 0.5)

        # State tracking
        self.complete = False
        self.active = True

    def update_text(self):
        """
        Update the displayed text with typewriter effect.
        """
        current_time = pygame.time.get_ticks()

        if self.line_complete:
            return

        if current_time - self.last_char_time >= self.type_speed:
            if self.char_index < len(self.target_text):
                self.display_text = self.target_text[: self.char_index + 1]
                self.char_index += 1
                self.last_char_time = current_time

                # Play typing sound occasionally (not for every character)
                if self.char_index % 3 == 0:
                    self.typing_sound.play()
            else:
                self.line_complete = True

    def next_line(self):
        """
        Advance to the next line of dialogue.
        """
        self.current_line += 1
        if self.current_line >= len(self.dialogue_lines):
            self.complete = True
            return

        self.target_text = self.dialogue_lines[self.current_line]
        self.display_text = ""
        self.char_index = 0
        self.line_complete = False

        # Update frame index for background changes
        # We'll change frames approximately every 2 dialogue lines
        new_frame = min(self.current_line // 2, len(self.frames) - 1)
        if new_frame != self.frame_index:
            self.fading_out = True
            self.next_frame_index = new_frame

    def update_fade(self):
        """
        Update fade transition between background frames.
        """
        if self.fading_out:
            self.fade_alpha += self.fade_speed
            if self.fade_alpha >= 255:
                self.fade_alpha = 255
                self.fading_out = False
                self.fading_in = True
                self.frame_index = self.next_frame_index
        elif self.fading_in:
            self.fade_alpha -= self.fade_speed
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.fading_in = False

    def update(self, dt):
        """
        Update the ending scene.

        @param dt: Delta time for frame-rate independent updates
        @return: True if scene is active, False if complete
        """
        self.update_text()
        self.update_fade()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.line_complete:
                        self.next_line()
                    else:
                        # Skip typing animation if space is pressed during typing
                        self.display_text = self.target_text
                        self.char_index = len(self.target_text)
                        self.line_complete = True

        return not self.complete

    def draw(self, surface):
        """
        Draw the ending scene.

        @param surface: Surface to draw on
        """
        # Draw current background frame
        surface.blit(self.frames[self.frame_index], (0, 0))

        # Draw fade overlay for transitions
        if self.fade_alpha > 0:
            fade_surface = pygame.Surface((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
            fade_surface.fill(constant.COLOR_BLACK)
            fade_surface.set_alpha(self.fade_alpha)
            surface.blit(fade_surface, (0, 0))

        # Draw dialogue text
        if self.display_text:
            text_surface = self.font.render(
                self.display_text, True, constant.COLOR_WHITE
            )
            text_outline = self.font.render(
                self.display_text, True, constant.COLOR_BLACK
            )

            # Center the text
            text_rect = text_surface.get_rect(
                center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2)
            )

            # Draw text outline
            for dx, dy in [
                (-config.OUTLINE_THICKNESS, 0),
                (config.OUTLINE_THICKNESS, 0),
                (0, -config.OUTLINE_THICKNESS),
                (0, config.OUTLINE_THICKNESS),
            ]:
                surface.blit(text_outline, (text_rect.x + dx, text_rect.y + dy))

            # Draw main text
            surface.blit(text_surface, text_rect)


class ScreenTransition:
    """
    Handles screen fade transitions between game states.

    Provides fade-to-black and fade-from-black effects for smooth
    transitions between screens.
    """

    def __init__(self):
        """
        Initialize the screen transition effect.
        """
        self.surface = pygame.Surface((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        self.surface.fill(constant.COLOR_BLACK)
        self.alpha = 0
        self.surface.set_alpha(self.alpha)
        self.fading_in = False
        self.fading_out = False
        self.fade_complete = False
        self.fade_callback = None

    def start_fade_out(self, callback=None):
        """
        Start fading to black.

        @param callback: Function to call when fade is complete
        """
        self.fading_out = True
        self.fading_in = False
        self.fade_complete = False
        self.alpha = 0
        self.fade_callback = callback

    def start_fade_in(self, callback=None):
        """
        Start fading from black.

        @param callback: Function to call when fade is complete
        """
        self.fading_in = True
        self.fading_out = False
        self.fade_complete = False
        self.alpha = config.TRANSITION_MAX_ALPHA
        self.fade_callback = callback

    def update(self):
        """
        Update the transition effect.
        """
        if self.fading_out:
            # Fading to black
            self.alpha += config.FADE_STEP
            if self.alpha >= config.TRANSITION_MAX_ALPHA:
                self.alpha = config.TRANSITION_MAX_ALPHA
                self.fading_out = False
                self.fade_complete = True
                if self.fade_callback:
                    self.fade_callback()

        elif self.fading_in:
            # Fading from black
            self.alpha -= config.FADE_STEP
            if self.alpha <= 0:
                self.alpha = 0
                self.fading_in = False
                self.fade_complete = True
                if self.fade_callback:
                    self.fade_callback()

        self.surface.set_alpha(self.alpha)

    def draw(self, surface):
        """
        Draw the transition effect on the screen.

        @param surface: Surface to draw on
        """
        if self.alpha > 0:
            surface.blit(self.surface, (0, 0))

    def is_active(self):
        """
        Check if a transition is currently active.

        @return: True if fade in or out is in progress
        """
        return self.fading_in or self.fading_out


class DialogueManager:
    """
    Manages dialogue display with a customizable frame and text progression.

    Used for storytelling between levels.
    """

    def __init__(
        self, dialogue_lines, frame_path, name="Aberrant", name_color=constant.COLOR_RED
    ):
        """
        Initialize the dialogue manager.

        @param dialogue_lines: List of dialogue lines to display
        @param frame_path: Path to the dialogue frame image
        @param name: Name of the character speaking
        @param name_color: Color of the character name
        """
        # Load and position the dialogue frame
        self.frame = pygame.image.load(frame_path).convert_alpha()
        self.frame = pygame.transform.scale(
            self.frame, (config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 4)
        )
        self.frame_rect = self.frame.get_rect(
            midbottom=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT - 20)
        )

        # Initialize dialogue properties
        self.font = pygame.font.Font(
            join(constant.FONTS_FOLDER, constant.PIXELLARI_FONT),
            config.DIALOGUE_FONT_SIZE,
        )
        self.lines = dialogue_lines
        self.current_line = 0
        self.name = name
        self.name_color = name_color
        self.active = True

        # Load sound with reduced volume
        self.next_dialogue_sound = pygame.mixer.Sound(constant.NEXT_DIALOGUE)
        self.next_dialogue_sound.set_volume(config.DIALOGUE_SOUND_VOLUME)

        # Render initial text surfaces
        self.render_text_surfaces()

    def render_text_surfaces(self):
        """
        Render text and outline surfaces for current dialogue line and name.
        """
        # Render dialogue text
        self.text = self.font.render(
            self.lines[self.current_line], True, constant.COLOR_WHITE
        )
        self.text_outline = self.font.render(
            self.lines[self.current_line], True, constant.COLOR_BLACK
        )

        # Render name text
        self.name_text = self.font.render(self.name, True, self.name_color)
        self.name_outline = self.font.render(self.name, True, constant.COLOR_BLACK)

        # Position the text elements
        self.name_rect = self.name_text.get_rect(
            midtop=(self.frame_rect.centerx + 35, self.frame_rect.top + 35)
        )
        self.text_rect = self.text.get_rect(
            center=(self.frame_rect.centerx + 35, self.frame_rect.centery + 10)
        )

    def update(self, events):
        """
        Update dialogue state based on player input.

        @param events: List of pygame events to process
        @return: True if dialogue is active, False if complete
        """
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.next_dialogue_sound.play()
                self.current_line += 1
                if self.current_line >= len(self.lines):
                    self.active = False
                else:
                    self.render_text_surfaces()
        return self.active

    def draw_outlined_text(
        self,
        surface,
        text_surf,
        outline_surf,
        rect,
        outline_offset=config.OUTLINE_THICKNESS,
    ):
        """
        Draw text with outline effect.

        @param surface: Surface to draw on
        @param text_surf: Text surface
        @param outline_surf: Outline surface
        @param rect: Rect for positioning
        @param outline_offset: Outline thickness
        """
        # Draw outline
        for dx, dy in [
            (-outline_offset, 0),
            (outline_offset, 0),
            (0, -outline_offset),
            (0, outline_offset),
            (-outline_offset, -outline_offset),
            (-outline_offset, outline_offset),
            (outline_offset, -outline_offset),
            (outline_offset, outline_offset),
        ]:
            surface.blit(outline_surf, (rect.x + dx, rect.y + dy))

        # Draw main text
        surface.blit(text_surf, rect)

    def draw(self, surface):
        """
        Draw the dialogue frame and current text.

        @param surface: Surface to draw on
        """
        if self.active:
            surface.blit(self.frame, self.frame_rect)

            # Draw name and text with outlines
            self.draw_outlined_text(
                surface, self.name_text, self.name_outline, self.name_rect
            )
            self.draw_outlined_text(
                surface, self.text, self.text_outline, self.text_rect
            )
