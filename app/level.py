"""
Level implementation with enemy spawning and narrative elements.
"""

import pygame
from pygame.math import Vector2
from pytmx.util_pygame import load_pygame
from os.path import join
from random import choice
import constant
import config
from shader import ShaderManager
from obstacle import Sprite, CollisionSprite
from player import Player
from weapon import WeaponManager
from enemy import (
    EnemyLoader,
    BlueOrc,
    BluePlant,
    GreenOrc,
    MagmaSlime,
    PurplePlant,
    RedPlant,
    ToxicSlime,
)
from ui import DialogueManager


class Level:
    """
    Base class for all game levels.

    Handles map loading, entity creation, and enemy spawning.
    """

    def __init__(
        self, all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game=None
    ):
        """
        Initialize the level.

        @param all_sprites: Group for all visible sprites
        @param collision_sprites: Group for collision sprites
        @param bullet_sprites: Group for bullet sprites
        @param enemy_sprites: Group for enemy sprites
        @param game: Game reference (optional for narrative features)
        """
        self.all_sprites = all_sprites
        self.collision_sprites = collision_sprites
        self.bullet_sprites = bullet_sprites
        self.enemy_sprites = enemy_sprites
        self.game = game

        # Map and entity attributes
        self.map_path = None
        self.map = None
        self.player = None
        self.weapon_manager = None
        self.spawn_positions = []
        self.enemy_frames = EnemyLoader.load_enemy_frames()

        # Setup audio
        self.impact_sound = pygame.mixer.Sound(constant.IMPACT_SOUND)
        self.impact_sound.set_volume(config.IMPACT_VOLUME)
        self.music = None

        # Initialize music-related attributes
        self.bgm = None
        self.bgm_playing = False
        self.bgm_volume = config.MUSIC_VOLUME

        # Dialogue mode for narrative levels
        self.dialogue_mode = False
        self.dialogue_manager = None

        # Enemy tracking
        self.enemy_counts = {
            constant.ENEMY_BLUE_ORC: 0,
            constant.ENEMY_BLUE_PLANT: 0,
            constant.ENEMY_GREEN_ORC: 0,
            constant.ENEMY_MAGMA_SLIME: 0,
            constant.ENEMY_PURPLE_PLANT: 0,
            constant.ENEMY_RED_PLANT: 0,
            constant.ENEMY_TOXIC_SLIME: 0,
        }
        self.enemy_limits = {
            constant.ENEMY_BLUE_ORC: 0,
            constant.ENEMY_BLUE_PLANT: 0,
            constant.ENEMY_GREEN_ORC: 0,
            constant.ENEMY_MAGMA_SLIME: 0,
            constant.ENEMY_PURPLE_PLANT: 0,
            constant.ENEMY_RED_PLANT: 0,
            constant.ENEMY_TOXIC_SLIME: 0,
        }
        self.total_enemies = 0
        self.remaining_enemies = 0
        self.enemies_killed = 0

        # Level state
        self.level_complete = False
        self.spawn_event_active = False
        self.enemy_event = pygame.event.custom_type()

        # Map title properties for narrative features
        self.map_label = ""
        self.map_name = ""
        self.map_frame_path = ""

        # Initialize shader manager and default shader
        self.shader_manager = ShaderManager()
        self.shader_manager.activate_effect("vignette")

    def load_map(self, map_path=None):
        """
        Load the level map using the path set by the level subclass.

        @param map_path: Path to the TMX map file (optional)
        """
        path = map_path if map_path else self.map_path
        if path:
            self.map = load_pygame(path)

    def create_ground(self):
        """
        Create ground tiles from the map.
        """
        for x, y, image in self.map.get_layer_by_name(constant.GROUND_LAYER).tiles():
            Sprite(
                (x * config.TILE_SIZE, y * config.TILE_SIZE), image, self.all_sprites
            )

    def create_objects(self):
        """
        Create object sprites from the map.
        """
        for obj in self.map.get_layer_by_name(constant.OBJECTS_LAYER):
            CollisionSprite(
                (obj.x, obj.y), obj.image, (self.all_sprites, self.collision_sprites)
            )

    def create_collisions(self):
        """
        Create invisible collision boundaries from the map.
        """
        for obj in self.map.get_layer_by_name(constant.COLLISIONS_LAYER):
            CollisionSprite(
                (obj.x, obj.y),
                pygame.Surface((obj.width, obj.height)),
                self.collision_sprites,
            )

    def create_entities(self):
        """
        Create player and enemy spawn positions from the map.
        """
        for obj in self.map.get_layer_by_name(constant.ENTITIES_LAYER):
            if obj.name == constant.PLAYER_ENTITY:
                self.player = Player(
                    (obj.x, obj.y), self.all_sprites, self.collision_sprites
                )

                # Create weapon manager
                self.weapon_manager = WeaponManager(
                    self.player,
                    (self.all_sprites, self.bullet_sprites),
                    self.enemy_sprites,
                )
            else:
                self.spawn_positions.append((obj.x, obj.y))

    def setup(self):
        """
        Setup the level by loading and initializing all elements.
        """
        self.load_map()
        self.create_ground()
        self.create_objects()
        self.create_collisions()
        self.create_entities()

        # Setup enemy counts and limits
        self.set_enemy_limits()
        self.total_enemies = sum(self.enemy_limits.values())
        self.remaining_enemies = self.total_enemies

        # Start enemy spawning
        self.start_enemy_spawning()

    def start_gameplay_after_dialog(self):
        """
        Start gameplay after dialogue with transition effects.

        Called when dialogue ends to smoothly transition to gameplay.
        """
        # Display map title and start enemy spawning if game reference exists
        if self.game and hasattr(self, "map_name") and hasattr(self, "map_frame_path"):
            self.game.show_map_title(self.map_name, self.map_frame_path)
            self.game.show_map_level(self.map_label)

        # Start enemy spawning
        pygame.time.set_timer(self.enemy_event, config.ENEMY_SPAWN_TIMER)

        # Start background music after dialogue
        if hasattr(self, "level_bgm") and hasattr(self, "level_bgm_volume"):
            self.play_bgm(self.level_bgm, self.level_bgm_volume, -1)

        # Transition in to gameplay
        if self.game and hasattr(self.game, "transition"):
            self.game.transition.start_fade_in()

    def set_enemy_limits(self):
        """
        Set the enemy spawn limits for the level.
        Override in subclasses to set different enemy counts.
        """
        pass

    def start_enemy_spawning(self):
        """
        Start the enemy spawn timer.
        """
        self.spawn_event_active = True
        pygame.time.set_timer(self.enemy_event, config.ENEMY_SPAWN_TIMER)

    def stop_enemy_spawning(self):
        """
        Stop the enemy spawn timer.
        """
        self.spawn_event_active = False
        pygame.time.set_timer(self.enemy_event, 0)

    def spawn_enemy(self):
        """
        Spawn a random enemy at a random spawn position.

        @return: True if enemy was spawned, False otherwise
        """
        if not self.spawn_positions:
            return False

        # Get available enemy types based on limits
        available_types = [
            enemy_type
            for enemy_type, limit in self.enemy_limits.items()
            if self.enemy_counts[enemy_type] < limit
        ]

        if not available_types:
            self.stop_enemy_spawning()
            return False

        # Select a random enemy type and spawn position
        enemy_type = choice(available_types)
        pos = choice(self.spawn_positions)
        frames = self.enemy_frames.get(enemy_type, {})

        # Create the appropriate enemy
        enemy_classes = {
            constant.ENEMY_BLUE_ORC: BlueOrc,
            constant.ENEMY_BLUE_PLANT: BluePlant,
            constant.ENEMY_GREEN_ORC: GreenOrc,
            constant.ENEMY_MAGMA_SLIME: MagmaSlime,
            constant.ENEMY_PURPLE_PLANT: PurplePlant,
            constant.ENEMY_RED_PLANT: RedPlant,
            constant.ENEMY_TOXIC_SLIME: ToxicSlime,
        }

        enemy_class = enemy_classes.get(enemy_type)
        if enemy_class:
            enemy_class(
                pos,
                frames,
                (self.all_sprites, self.enemy_sprites),
                self.player,
                self.collision_sprites,
            )

            self.enemy_counts[enemy_type] += 1
            return True

        return False

    def bullet_collision(self):
        """
        Check for bullet collisions with enemies.
        """
        if self.bullet_sprites:
            for bullet in self.bullet_sprites:
                # Handle explosive bullets separately
                if hasattr(bullet, "has_exploded") and not bullet.has_exploded:
                    for sprite in self.collision_sprites:
                        if sprite.rect.colliderect(bullet.rect):
                            # Track kills from explosion
                            kills = bullet.explode(self.enemy_sprites)
                            if self.game:
                                self.game.score.increase(5000 * kills)
                            self.enemies_killed += kills
                            self.remaining_enemies -= kills
                            if self.remaining_enemies <= 0:
                                self.level_complete = True
                            break

                # Regular bullet collision detection
                collision_sprites = pygame.sprite.spritecollide(
                    bullet, self.enemy_sprites, False, pygame.sprite.collide_mask
                )
                if collision_sprites:
                    self.impact_sound.play()

                    if hasattr(bullet, "has_exploded") and not bullet.has_exploded:
                        # Track kills from explosion
                        kills = bullet.explode(self.enemy_sprites)
                        if self.game:
                            self.game.score.increase(5000 * kills)
                        self.enemies_killed += kills
                        self.remaining_enemies -= kills
                        if self.remaining_enemies <= 0:
                            self.level_complete = True
                    else:
                        # Regular bullets damage handling
                        for sprite in collision_sprites:
                            if not sprite.is_dying and sprite.take_damage(
                                bullet.damage
                            ):
                                if self.game:
                                    self.game.score.increase(5000)
                                self.enemies_killed += 1
                                self.remaining_enemies -= 1
                                if self.remaining_enemies <= 0:
                                    self.level_complete = True
                        bullet.kill()

    def process_weapon_input(self, event):
        """
        Process weapon-related input events.

        @param event: Pygame event to process
        """
        if hasattr(self, "weapon_manager"):
            # Capture the return value from handle_input
            weapon_changed = self.weapon_manager.handle_input(event)

            # Show weapon indicator if weapon was changed and game has the indicator
            if weapon_changed and hasattr(self.game, "weapons_indicator"):
                self.game.weapons_indicator.show()

    def is_complete(self):
        """
        Check if the level is complete.

        @return: True if level is complete, False otherwise

        """
        return self.level_complete

    def play_bgm(self, music_path=None, volume=None, Loops=-1):
        """
        Play background music for the level.

        @param music_path: Path to the music file (optional)
        @param volume: Volume level (0.0 to 1.0) (optional)
        @param loops: Number of loops (-1 for infinite)
        @return: True if music started successfully, False otherwise
        """
        # Stop any currently playing music first
        self.stop_bgm()

        # Set up new music
        if not hasattr(self, "bgm") or self.bgm is None:
            self.bgm = pygame.mixer.Sound(music_path)
        if volume:
            self.bgm.set_volume(volume)

        # Start playing the music
        self.bgm.play(loops=Loops)
        self.bgm_playing = True
        return True

    def stop_bgm(self):
        """
        Stop the background music.

        @return: True if music was stopped, False otherwise
        """
        if (
            hasattr(self, "bgm_playing")
            and self.bgm_playing
            and hasattr(self, "bgm")
            and self.bgm is not None
        ):
            self.bgm.stop()
            self.bgm_playing = False
            return True
        return False

    def update(self, dt, events=None):
        """
        Update level state, including dialogue handling.

        @param dt: Delta time for frame-rate independent updates
        @param events: Optional list of events for dialogue handling
        """
        # Handle dialogue mode
        if (
            hasattr(self, "dialogue_mode")
            and self.dialogue_mode
            and self.dialogue_manager
        ):
            if not self.dialogue_manager.update(events or []):
                self.dialogue_mode = False

                # Use transition effects
                if self.game and hasattr(self.game, "transition"):
                    # Start fade out from dialogue, then fade in to gameplay
                    self.game.transition.start_fade_out(
                        self.start_gameplay_after_dialog
                    )
                else:
                    # Fallback if transition not available
                    self.start_gameplay_after_dialog()
                return

        # Check if player just died
        if (
            hasattr(self, "player")
            and hasattr(self.player, "is_dying")
            and self.player.is_dying
            and not hasattr(self, "_weapon_removed")
        ):
            # Remove all weapons
            if hasattr(self, "weapon_manager"):
                self.weapon_manager.remove_all_weapons()
            # Set flag to prevent removing weapons multiple times
            self._weapon_removed = True

        # Update all sprites
        if hasattr(self, "all_sprites"):
            self.all_sprites.update(dt)

        # Update shader effects
        if hasattr(self, "shader_manager"):
            self.shader_manager.update(dt)

    def draw(self, surface):
        """
        Draw the level.

        @param surface: Surface to draw on
        """
        if (
            hasattr(self, "dialogue_mode")
            and self.dialogue_mode
            and hasattr(self, "dialogue_manager")
        ):
            # Draw dialogue screen
            surface.fill(constant.COLOR_BLACK)
            self.dialogue_manager.draw(surface)
        else:
            # Draw regular game
            surface.fill(constant.COLOR_BLACK)
            self.all_sprites.draw(self.player.rect.center)

            # Apply shader effects directly to the surface - no need to copy
            if hasattr(self, "shader_manager"):
                # Apply effects to the main surface directly
                self.shader_manager.apply_effects(surface)


class LevelOne(Level):
    """
    First level implementation with narrative introduction.
    """

    def __init__(
        self, all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game=None
    ):
        """
        Initialize the first level.

        @param all_sprites: Group for all visible sprites
        @param collision_sprites: Group for collision sprites
        @param bullet_sprites: Group for bullet sprites
        @param enemy_sprites: Group for enemy sprites
        @param game: Game reference for UI and progression
        """
        super().__init__(
            all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game
        )

        # Set map path
        self.map_path = constant.L1_MAP

        # Set level-specific shader effects
        self.shader_manager.activate_effect("vignette")

        # Use map info from constants
        if game:
            map_info = constant.MAP_INFO["LevelOne"]
            self.map_label = map_info["label"]
            self.map_name = map_info["name"]
            self.map_frame_path = map_info["frame"]
            self.level_bgm = map_info["bgm"]
            self.level_bgm_volume = map_info["bgm_volume"]

            # Set dialogue mode
            self.dialogue_mode = True
            self.frame_path = constant.VEYRA_DIALOGUE
            self.dialogue_manager = DialogueManager(
                map_info["dialogue"],
                self.frame_path,
                name="Veyra",
                name_color=constant.COLOR_PURPLE,
            )

        # Setup the level
        self.setup()

    def set_enemy_limits(self):
        """
        Set enemy limits for Level One.
        """
        self.enemy_limits[constant.ENEMY_BLUE_ORC] = 0
        self.enemy_limits[constant.ENEMY_BLUE_PLANT] = 5
        self.enemy_limits[constant.ENEMY_GREEN_ORC] = 0
        self.enemy_limits[constant.ENEMY_MAGMA_SLIME] = 0
        self.enemy_limits[constant.ENEMY_PURPLE_PLANT] = 5
        self.enemy_limits[constant.ENEMY_RED_PLANT] = 5
        self.enemy_limits[constant.ENEMY_TOXIC_SLIME] = 0


class LevelTwo(Level):
    """
    Second level implementation.
    """

    def __init__(
        self, all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game=None
    ):
        """
        Initialize the second level.

        @param all_sprites: Group for all visible sprites
        @param collision_sprites: Group for collision sprites
        @param bullet_sprites: Group for bullet sprites
        @param enemy_sprites: Group for enemy sprites
        @param game: Game reference for UI and progression
        """
        super().__init__(
            all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game
        )

        # Set map path
        self.map_path = constant.L2_MAP

        # Set level-specific shader effects
        self.shader_manager.activate_effect("blue_tint")

        # Use map info from constants
        if game:
            map_info = constant.MAP_INFO["LevelTwo"]
            self.map_label = map_info["label"]
            self.map_name = map_info["name"]
            self.map_frame_path = map_info["frame"]
            self.level_bgm = map_info["bgm"]
            self.level_bgm_volume = map_info["bgm_volume"]

            # Set dialogue mode
            self.dialogue_mode = True
            self.frame_path = constant.VEYRA_DIALOGUE
            self.dialogue_manager = DialogueManager(
                map_info["dialogue"],
                self.frame_path,
                name="Veyra",
                name_color=constant.COLOR_PURPLE,
            )

        # Setup the level
        self.setup()

    def set_enemy_limits(self):
        """
        Set enemy limits for Level Two.
        """
        self.enemy_limits[constant.ENEMY_BLUE_ORC] = 15
        self.enemy_limits[constant.ENEMY_BLUE_PLANT] = 0
        self.enemy_limits[constant.ENEMY_GREEN_ORC] = 15
        self.enemy_limits[constant.ENEMY_MAGMA_SLIME] = 0
        self.enemy_limits[constant.ENEMY_PURPLE_PLANT] = 0
        self.enemy_limits[constant.ENEMY_RED_PLANT] = 0
        self.enemy_limits[constant.ENEMY_TOXIC_SLIME] = 0


class LevelThree(Level):
    """
    Third level implementation.
    """

    def __init__(
        self, all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game=None
    ):
        """
        Initialize the third level.

        @param all_sprites: Group for all visible sprites
        @param collision_sprites: Group for collision sprites
        @param bullet_sprites: Group for bullet sprites
        @param enemy_sprites: Group for enemy sprites
        @param game: Game reference for UI and progression
        """
        super().__init__(
            all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game
        )

        # Set map path
        self.map_path = constant.L3_MAP

        # Set level-specific shader effects
        self.shader_manager.activate_effect("sepia")

        # Use map info from constants
        if game:
            map_info = constant.MAP_INFO["LevelThree"]
            self.map_label = map_info["label"]
            self.map_name = map_info["name"]
            self.map_frame_path = map_info["frame"]
            self.level_bgm = map_info["bgm"]
            self.level_bgm_volume = map_info["bgm_volume"]

            # Set dialogue mode
            self.dialogue_mode = True
            self.frame_path = constant.VEYRA_DIALOGUE
            self.dialogue_manager = DialogueManager(
                map_info["dialogue"],
                self.frame_path,
                name="Veyra",
                name_color=constant.COLOR_PURPLE,
            )

        # Setup the level
        self.setup()

    def set_enemy_limits(self):
        """
        Set enemy limits for Level Three.
        """
        self.enemy_limits[constant.ENEMY_BLUE_ORC] = 0
        self.enemy_limits[constant.ENEMY_BLUE_PLANT] = 0
        self.enemy_limits[constant.ENEMY_GREEN_ORC] = 0
        self.enemy_limits[constant.ENEMY_MAGMA_SLIME] = 10
        self.enemy_limits[constant.ENEMY_PURPLE_PLANT] = 10
        self.enemy_limits[constant.ENEMY_RED_PLANT] = 10
        self.enemy_limits[constant.ENEMY_TOXIC_SLIME] = 10


class LevelFour(Level):
    """
    Fourth level implementation.
    """

    def __init__(
        self, all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game=None
    ):
        """
        Initialize the fourth level.

        @param all_sprites: Group for all visible sprites
        @param collision_sprites: Group for collision sprites
        @param bullet_sprites: Group for bullet sprites
        @param enemy_sprites: Group for enemy sprites
        @param game: Game reference for UI and progression
        """
        super().__init__(
            all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game
        )

        # Set map path
        self.map_path = constant.L4_MAP

        # Set level-specific shader effects
        self.shader_manager.activate_effect("scanlines")

        # Use map info from constants
        if game:
            map_info = constant.MAP_INFO["LevelFour"]
            self.map_label = map_info["label"]
            self.map_name = map_info["name"]
            self.map_frame_path = map_info["frame"]
            self.level_bgm = map_info["bgm"]
            self.level_bgm_volume = map_info["bgm_volume"]

            # Set dialogue mode
            self.dialogue_mode = True
            self.frame_path = constant.VEYRA_DIALOGUE
            self.dialogue_manager = DialogueManager(
                map_info["dialogue"],
                self.frame_path,
                name="Veyra",
                name_color=constant.COLOR_PURPLE,
            )

        # Setup the level
        self.setup()

    def set_enemy_limits(self):
        """
        Set enemy limits for Level Four.
        """
        self.enemy_limits[constant.ENEMY_BLUE_ORC] = 15
        self.enemy_limits[constant.ENEMY_BLUE_PLANT] = 0
        self.enemy_limits[constant.ENEMY_GREEN_ORC] = 10
        self.enemy_limits[constant.ENEMY_MAGMA_SLIME] = 10
        self.enemy_limits[constant.ENEMY_PURPLE_PLANT] = 0
        self.enemy_limits[constant.ENEMY_RED_PLANT] = 0
        self.enemy_limits[constant.ENEMY_TOXIC_SLIME] = 15


class LevelFive(Level):
    """
    Fifth level implementation.
    """

    def __init__(
        self, all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game=None
    ):
        """
        Initialize the final level.

        @param all_sprites: Group for all visible sprites
        @param collision_sprites: Group for collision sprites
        @param bullet_sprites: Group for bullet sprites
        @param enemy_sprites: Group for enemy sprites
        @param game: Game reference for UI and progression
        """
        super().__init__(
            all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game
        )

        # Set map path
        self.map_path = constant.L5_MAP

        # Set level-specific shader effects
        self.shader_manager.activate_effect("vignette")
        self.shader_manager.activate_effect("noise")

        # Use map info from constants
        if game:
            map_info = constant.MAP_INFO["LevelFive"]
            self.map_label = map_info["label"]
            self.map_name = map_info["name"]
            self.map_frame_path = map_info["frame"]
            self.level_bgm = map_info["bgm"]
            self.level_bgm_volume = map_info["bgm_volume"]

            # Set dialogue mode
            self.dialogue_mode = True
            self.frame_path = constant.VEYRA_DIALOGUE
            self.dialogue_manager = DialogueManager(
                map_info["dialogue"],
                self.frame_path,
                name="Veyra",
                name_color=constant.COLOR_PURPLE,
            )

        # Setup the level
        self.setup()

    def set_enemy_limits(self):
        """
        Set enemy limits for Level Five (final boss level).
        """
        self.enemy_limits[constant.ENEMY_BLUE_ORC] = 10
        self.enemy_limits[constant.ENEMY_BLUE_PLANT] = 10
        self.enemy_limits[constant.ENEMY_GREEN_ORC] = 10
        self.enemy_limits[constant.ENEMY_MAGMA_SLIME] = 5
        self.enemy_limits[constant.ENEMY_PURPLE_PLANT] = 10
        self.enemy_limits[constant.ENEMY_RED_PLANT] = 5
        self.enemy_limits[constant.ENEMY_TOXIC_SLIME] = 10


class LevelSix(Level):
    '''
    Sixth level implementation.
    '''

    def __init__(
        self, all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game=None
    ):
        '''
        Initialize the sixth level.

        @param all_sprites: Group for all visible sprites
        @param collision_sprites: Group for collision sprites
        @param bullet_sprites: Group for bullet sprites
        @param enemy_sprites: Group for enemy sprites
        @param game: Game reference for UI and progression
        '''
        super().__init__(
            all_sprites, collision_sprites, bullet_sprites, enemy_sprites, game
        )

        # Set map path
        self.map_path = constant.L6_MAP

        # Set level-specific shader effects
        self.shader_manager.activate_effect("vignette")
        self.shader_manager.activate_effect("noise")  # Additional effect
        
        # Use map info from constants
        if game:
            map_info = constant.MAP_INFO["LevelSix"]
            self.map_label = map_info["label"]
            self.map_name = map_info["name"]
            self.map_frame_path = map_info["frame"]
            self.level_bgm = map_info["bgm"]
            self.level_bgm_volume = map_info["bgm_volume"]

            # Set dialogue mode
            self.dialogue_mode = True
            self.frame_path = constant.VEYRA_DIALOGUE
            self.dialogue_manager = DialogueManager(
                map_info["dialogue"],
                self.frame_path,
                name="Veyra",
                name_color=constant.COLOR_PURPLE,
            )
            
        # Setup the level
        self.setup()
        
    def set_enemy_limits(self):
        """
        Set enemy limits for Level Six.
        """
        self.enemy_limits[constant.ENEMY_BLUE_ORC] = 25
        self.enemy_limits[constant.ENEMY_BLUE_PLANT] = 5
        self.enemy_limits[constant.ENEMY_GREEN_ORC] = 25
        self.enemy_limits[constant.ENEMY_MAGMA_SLIME] = 5
        self.enemy_limits[constant.ENEMY_PURPLE_PLANT] = 5
        self.enemy_limits[constant.ENEMY_RED_PLANT] = 5
        self.enemy_limits[constant.ENEMY_TOXIC_SLIME] = 15

class LevelSeven(Level):
    pass