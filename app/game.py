"""
Main game implementation with state management.
"""

import pygame
import constant
import config
from camera import Camera
from level import LevelOne, LevelTwo, LevelThree, LevelFour, LevelFive, LevelSix
from ui import (
    Health,
    Score,
    PauseButton,
    WASDKeys,
    ShootKey,
    MapTitle,
    CurrentLevel,
    EnemyCount,
    WeaponsIndicator,
    LoadingScreen,
    TitleScreen,
    DeathScreen,
    ScoreScreen,
    PauseScreen,
    EndingScene,
    ScreenTransition,
)


class Game:
    """
    Main game class that manages game state and main loop.

    Handles screen transitions, level initialization, UI elements,
    player input, and game progression.
    """

    def __init__(self):
        """
        Initialize the game.
        """
        # Setup pygame
        pygame.init()
        self.display_surface = pygame.display.set_mode(
            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        )
        pygame.display.set_caption(constant.WINDOW_CAPTION)
        self.clock = pygame.time.Clock()
        self.running = True

        # Screen states
        self.current_screen = constant.SCREEN_TITLE
        self.title_screen = TitleScreen()
        self.game_started = False

        # Player HUD
        self.score = Score()
        self.current_level_ui = CurrentLevel()
        self.enemy_count = EnemyCount()
        self.health = None
        self.weapons_indicator = None
        self.pause_button = PauseButton()
        self.wasd_keys = WASDKeys()
        self.shoot_key = ShootKey()
        self.map_title = MapTitle()
        self.pause_menu = PauseScreen(self)
        self.show_pause_menu = False
        self.transition = ScreenTransition()
        self.next_screen_action = None

        # Create sprite groups
        self.all_sprites = Camera()
        self.collision_sprites = pygame.sprite.Group()
        self.bullet_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()

        # Initialize title screen music
        self.play_bgm(constant.TITLE_BGM, config.TITLE_BGM_VOLUME, -1)

        # Game level
        self.level = None
        self.level_sequence = [LevelOne, LevelTwo, LevelThree, LevelFour, LevelFive, LevelSix]
        self.starting_level_index = 0
        self.current_level_index = 0
        self.current_level_number = 1
        self.max_levels = config.MAX_LEVELS
        self.level_complete_sound = pygame.mixer.Sound(constant.LEVEL_COMPLETE_SOUND)
        self.level_complete_sound.set_volume(config.LEVEL_COMPLETE_VOLUME)
        self.death_wait_active = False
        self.death_wait_time = 0

        # Player low health effect
        original_vignette = pygame.image.load(constant.LOW_HEALTH_PATH).convert_alpha()
        self.vignette_surface = pygame.transform.scale(
            original_vignette, (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        )
        self.vignette_surface.set_alpha(config.VIGNETTE_ALPHA)
        self.vignette_active = False

    def process_events(self):
        """
        Process gameplay events.

        @return: List of processed events
        """
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False

            # Process weapon input if level exists and has a weapon manager
            if self.level and hasattr(self.level, "weapon_manager"):
                self.level.process_weapon_input(event)

            # Only process enemy spawn events if level exists
            if (
                self.level
                and event.type == self.level.enemy_event
                and not getattr(self.level, "dialogue_mode", False)
            ):
                self.level.spawn_enemy()

        # Update pause button hover state
        mouse_pos = pygame.mouse.get_pos()
        self.pause_button.update(mouse_pos)
        return events

    def input(self):
        """
        Process player input.
        """
        if self.level and pygame.mouse.get_pressed()[0]:
            if hasattr(self.level, "weapon_manager"):
                self.level.weapon_manager.shoot()

    def get_level_class(self, level_number):
        """
        Get the appropriate level class for the given level number.

        @param level_number: Level number to get class for
        @return: Level class
        """
        level_classes = {
            1: LevelOne,
            2: LevelTwo,
            3: LevelThree,
            4: LevelFour,
            5: LevelFive,
            6: LevelSix,
        }
        return level_classes.get(level_number, LevelOne)

    def initialize_level(self, level_number=None):
        """
        Initialize a new level.

        @param level_number: Level number to initialize
        """
        # Stop any existing music
        self.stop_music()

        # Clear existing sprite groups
        self.all_sprites.empty()
        self.collision_sprites.empty()
        self.bullet_sprites.empty()
        self.enemy_sprites.empty()
        self.show_pause_menu = False

        # Use either level_number or current_level_index to determine which level to load
        if level_number is not None:
            level_class = self.get_level_class(level_number)
            self.current_level_number = level_number
            # Find corresponding index in level_sequence
            for i, cls in enumerate(self.level_sequence):
                if cls == level_class:
                    self.current_level_index = i
                    break
        else:
            level_class = self.level_sequence[self.current_level_index]
            self.current_level_number = self.current_level_index + 1

        # Initialize the level
        self.level = level_class(
            self.all_sprites,
            self.collision_sprites,
            self.bullet_sprites,
            self.enemy_sprites,
            self,
        )

        # Reset health UI to use the new player
        self.health = Health(self.level.player)

        # Initialize weapons indicator if level has weapon manager
        if hasattr(self.level, "weapon_manager"):
            self.weapons_indicator = WeaponsIndicator(self.level.weapon_manager)

        # Reset score only if starting fresh game
        if level_number == 1 or (
            level_number is None and self.current_level_index == 0
        ):
            self.score.reset()

        # Update enemy count
        if hasattr(self.level, "total_enemies"):
            self.enemy_count = EnemyCount(self.level.total_enemies)

    def restart_level(self):
        """
        Restart the current level after player death.
        """
        # Stop enemy spawn events
        if self.level:
            pygame.time.set_timer(self.level.enemy_event, 0)

        # Reinitialize the current level
        self.initialize_level(self.current_level_number)

        # Close the pause menu
        self.show_pause_menu = False

    def button_click_sound(self):
        """
        Play the button click sound.
        """
        sound = pygame.mixer.Sound(constant.BUTTON_SOUND)
        sound.set_volume(config.BUTTON_CLICK_VOLUME)
        sound.play()

    def play_bgm(self, music_path=None, volume=None, Loops=-1):
        """
        Play background music for the game.

        @param music_path: Path to the music file (optional)
        @param volume: Volume level (0.0 to 1.0) (optional)
        @param loops: Number of loops (-1 for infinite)
        @return: True if music started successfully, False otherwise
        """
        # Stop any currently playing music first
        self.stop_music()

        # Set the music path and volume
        self.bgm = pygame.mixer.Sound(music_path)
        self.bgm.set_volume(volume)

        # Start playing the music
        self.bgm.play(loops=Loops)
        self.bgm_playing = True
        return True

    def stop_music(self):
        """
        Stop the current music track.
        """
        pygame.mixer.music.stop()

        # Also stop any Sound object being tracked
        if hasattr(self, "bgm") and self.bgm is not None:
            self.bgm.stop()
            self.bgm_playing = False

        # Check if level exists before trying to stop its music
        if hasattr(self, "level") and self.level is not None:
            if hasattr(self.level, "stop_bgm"):
                self.level.stop_bgm()

    def check_level_complete(self):
        """
        Check if current level is complete and proceed to next level.
        Ensures all music stops before transitions.
        """
        if hasattr(self.level, "is_complete") and self.level.is_complete():
            # Play completion sound
            self.level_complete_sound.play()

            # Stop the level's background music
            if hasattr(self.level, "stop_bgm"):
                self.level.stop_bgm()

            def show_score_screen():
                if self.current_level_number < self.max_levels:
                    # Show score screen for normal levels
                    action = self.show_interactive_screen(
                        ScoreScreen(self.score.score, False)
                    )
                    if action == "next":

                        def load_next_level():
                            self.current_level_number += 1
                            self.current_level_index += 1
                            self.initialize_level(self.current_level_number)
                            self.transition.start_fade_in()

                        self.transition.start_fade_out(load_next_level)
                    elif action == "menu":
                        self.return_to_menu()
                else:
                    # Last level - show score screen with ending option
                    action = self.show_interactive_screen(
                        ScoreScreen(self.score.score, True)
                    )

                    if action == "ending":
                        self.show_ending_scene()
                    elif action == "continue":  # Fallback in case action name mismatch
                        self.show_ending_scene()
                    elif action == "menu":
                        self.return_to_menu()

            self.transition.start_fade_out(show_score_screen)

    def show_ending_scene(self):
        """
        Display the ending scene after completing the final level.
        """
        self.ending_scene = EndingScene(self)

        # Stop any existing music
        self.stop_music()

        # Play ending music if available
        if hasattr(constant, "ENDING_BGM"):
            self.play_bgm(constant.ENDING_BGM, config.MUSIC_VOLUME, -1)

        # Fade in to ending scene
        self.transition.start_fade_in()

        waiting = True
        while waiting:
            dt = self.clock.tick() / 1000

            # Update ending scene
            if not self.ending_scene.update(dt):
                # Scene is complete, return to menu
                waiting = False

                def return_to_menu_after_ending():
                    self.return_to_menu()

                self.transition.start_fade_out(return_to_menu_after_ending)

            # Render ending scene
            self.ending_scene.draw(self.display_surface)

            # Update and draw transition
            self.transition.update()
            self.transition.draw(self.display_surface)

            pygame.display.update()

    def update(self, dt, events=None):
        """
        Update game state based on current screen.

        @param dt: Delta time for frame-rate independent updates
        @param events: List of pygame events to process
        """
        if self.current_screen == constant.SCREEN_TITLE:
            action = self.title_screen.update(dt)

            if action == "play":
                self.button_click_sound()

                def start_game():
                    self.stop_music()
                    self.current_level_index = self.starting_level_index
                    self.current_level_number = self.starting_level_index + 1
                    self.loading_screen = LoadingScreen()
                    self.current_screen = constant.SCREEN_LOADING
                    self.game_started = True

                self.transition.start_fade_out(start_game)
            elif action == "settings":
                self.button_click_sound()
                pass
            elif action == "exit":
                self.button_click_sound()
                self.running = False

        elif self.current_screen == constant.SCREEN_LOADING:
            if not self.loading_screen.update():

                def transition_to_game():
                    self.current_screen = constant.SCREEN_GAME
                    self.initialize_level(self.current_level_number)

                    # Initialize health only after level is created
                    if self.health is None and self.level and self.level.player:
                        self.health = Health(self.level.player)

                    # Start fade in to game
                    self.transition.start_fade_in()

                self.transition.start_fade_out(transition_to_game)

        elif self.current_screen == constant.SCREEN_GAME:
            # Don't process additional inputs during dialogue mode
            if not getattr(self.level, "dialogue_mode", False):
                for event in events:
                    # Debug key to complete level
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_f:
                        # Eliminate all enemies
                        for enemy in self.enemy_sprites:
                            enemy.kill()
                        # Mark level as complete
                        if hasattr(self.level, "total_enemies"):
                            self.level.remaining_enemies = 0
                            self.level.level_complete = True
                        # Stop enemy spawning
                        pygame.time.set_timer(self.level.enemy_event, 0)

                    # Handle pause button
                    if self.pause_button.is_clicked(event):
                        self.button_click_sound()
                        self.show_pause_menu = not self.show_pause_menu

                    # Process pause menu actions
                    if self.show_pause_menu:
                        action = self.pause_menu.handle_event(event)
                        if action == "resume":
                            self.button_click_sound()
                            self.show_pause_menu = False
                        elif action == "quit":
                            self.button_click_sound()
                            self.starting_level_index = self.current_level_index
                            self.return_to_menu()
                            return
                        elif action == "settings":
                            self.button_click_sound()
                            pass

            # Update map-related UI
            self.map_title.update(dt)

            # Update weapon cooldown and bullet collision
            if hasattr(self.level, "weapon_manager"):
                self.level.weapon_manager.gun_timer()

            # Update weapon indicator
            if self.weapons_indicator:
                self.weapons_indicator.update(dt)

            self.level.bullet_collision()

            # Low health effect only if health exists
            if self.health and self.level.player:
                self.vignette_active = self.level.player.health <= 25

            # Check if player is alive or waiting for restart after death
            if (
                hasattr(self.level.player, "is_alive")
                and not self.level.player.is_alive()
            ):
                if not self.death_wait_active:
                    self.death_wait_active = True
                    self.death_wait_time = pygame.time.get_ticks()
                else:
                    # Check if delay time has passed
                    current_time = pygame.time.get_ticks()
                    if (
                        current_time - self.death_wait_time
                        >= config.PLAYER_DEATH_RESTART_DELAY
                    ):
                        # Reset the death wait state
                        self.death_wait_active = False

                        # Stop level BGM before playing death music
                        if self.level and hasattr(self.level, "stop_bgm"):
                            self.level.stop_bgm()

                        # Play death music
                        self.play_bgm(
                            constant.PLAYER_DEATH_BGM, config.PLAYER_DEATH_VOLUME, -1
                        )

                        def show_death_screen():
                            action = self.show_interactive_screen(
                                DeathScreen(self.score.score)
                            )
                            if action == "continue":

                                def restart_level():
                                    self.stop_music()  # Stop death music
                                    self.restart_level()
                                    self.transition.start_fade_in()

                                self.transition.start_fade_out(restart_level)
                            elif action == "menu":
                                self.starting_level_index = self.current_level_index
                                self.return_to_menu()

                        self.transition.start_fade_out(show_death_screen)
            else:
                # Player is alive, reset death wait state
                self.death_wait_active = False

            # Check for level completion
            self.check_level_complete()

            # Update enemy count
            if hasattr(self.level, "remaining_enemies"):
                self.enemy_count.update(self.level.remaining_enemies)

            # Update level state
            if hasattr(self.level, "update"):
                self.level.update(dt, events)

    def show_interactive_screen(self, screen):
        """
        Display an interactive screen and handle user input with transitions.

        @param screen: The screen object to display (DeathScreen or ScoreScreen)
        @return: The action selected by the user
        """
        # Start with a fade in
        self.transition.start_fade_in()

        waiting = True
        selected_action = None

        while waiting:
            dt = self.clock.tick() / 1000

            for event in pygame.event.get():
                action = screen.handle_event(event)
                if action in [
                    "continue",
                    "next",
                    "menu",
                    "ending",
                ]:  # Added "ending" to recognized actions
                    # Play sound when button is called
                    self.button_click_sound()

                    # Start fade out when an action is selected
                    selected_action = action

                    def complete_transition():
                        nonlocal waiting
                        waiting = False

                    self.transition.start_fade_out(complete_transition)

                if event.type == pygame.QUIT:
                    self.running = False
                    waiting = False
                    return "menu"

            # Draw screen
            screen.draw(self.display_surface)

            # Update and draw transition
            self.transition.update()
            self.transition.draw(self.display_surface)

            pygame.display.update()

        return selected_action

    def show_map_title(self, map_name, frame_path):
        """
        Trigger the map title display with given name and frame.

        @param map_name: Name of the map to display
        @param frame_path: Path to the frame image
        """
        self.map_title.show(map_name, frame_path)

    def show_map_level(self, map_label):
        """
        Trigger the map level display with given label.

        @param map_label: Level label to display
        """
        self.current_level_ui.show_map_level(map_label)

    def return_to_menu(self):
        """
        Reset game state and return to the title screen with transition.
        """

        def transition_to_menu():
            # Ensure level music is stopped
            if self.level and hasattr(self.level, "stop_bgm"):
                self.level.stop_bgm()

            # Stop any other game music
            self.stop_music()

            # Play title music
            self.play_bgm(constant.TITLE_BGM, config.TITLE_BGM_VOLUME, -1)

            # Reset game state
            self.level = None
            self.score.reset()
            self.current_screen = constant.SCREEN_TITLE
            self.show_pause_menu = False

            # Fade in to title
            self.transition.start_fade_in()

        self.transition.start_fade_out(transition_to_menu)

    def render(self):
        """
        Render the game.
        """
        if self.current_screen == constant.SCREEN_TITLE:
            self.title_screen.draw(self.display_surface)
        elif self.current_screen == constant.SCREEN_LOADING:
            self.loading_screen.draw(self.display_surface)
        elif self.current_screen == constant.SCREEN_GAME:
            # Draw the level
            if hasattr(self.level, "draw"):
                self.level.draw(self.display_surface)
            else:
                # Default drawing for levels
                self.display_surface.fill(constant.COLOR_BLACK)
                self.all_sprites.draw(self.player.rect.center)

            # Apply low health vignette if active
            if self.vignette_active:
                self.display_surface.blit(self.vignette_surface, (0, 0))

            # Don't draw UI elements during dialogue
            if not getattr(self.level, "dialogue_mode", False):
                # Always draw the health UI if it exists
                if self.health:
                    self.health.draw(self.display_surface)

                # Draw weapon indicator if it exists
                if self.weapons_indicator:
                    self.weapons_indicator.draw(self.display_surface)

                # Draw UI elements
                self.score.draw(self.display_surface)
                self.current_level_ui.draw(self.display_surface)
                self.enemy_count.draw(self.display_surface)
                self.pause_button.draw(self.display_surface)
                self.wasd_keys.draw(self.display_surface)
                self.shoot_key.draw(self.display_surface)
                self.map_title.draw(self.display_surface)

                # Draw pause menu if active
                if self.show_pause_menu:
                    self.pause_menu.draw(self.display_surface)

        pygame.display.update()

    def run(self):
        """
        Run the main game loop.
        """
        while self.running:
            dt = self.clock.tick() / 1000  # Convert to seconds

            # Process events for game screen only
            events = (
                self.process_events()
                if self.current_screen == constant.SCREEN_GAME
                else []
            )

            # Update transition effect
            self.transition.update()

            # Skip other updates if transition is active
            if not self.transition.is_active():
                # Handle input and update based on current screen
                if self.current_screen == constant.SCREEN_GAME:
                    self.input()
                    self.update(dt, events)
                elif self.current_screen == "ending":  # New screen state for ending
                    # Handle ending scene update
                    if hasattr(self, "ending_scene"):
                        if not self.ending_scene.update(dt):
                            # Ending scene is complete, return to menu
                            self.return_to_menu()
                else:
                    self.update(dt)

            # Render the current screen
            if self.current_screen == "ending":  # Render ending scene
                if hasattr(self, "ending_scene"):
                    self.ending_scene.draw(self.display_surface)
            else:
                self.render()

            # Draw transition on top
            self.transition.draw(self.display_surface)

            # Update display
            pygame.display.update()

        # Clean up when exiting
        pygame.quit()
