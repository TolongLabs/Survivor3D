"""
Player implementation for the game with animation system and health mechanics.
"""

import pygame
import os
from os.path import join
from os import walk
import constant
import config
import random
import math


class Player(pygame.sprite.Sprite):
    """
    Player character class that handles movement, animation, and collision.

    Controls player movement, handles collisions, manages health and shield,
    and handles animations for different states and directions.
    """

    def __init__(self, pos, groups, collision_sprites):
        """
        Initialize the player sprite.

        @param pos: Initial position tuple (x, y)
        @param groups: Sprite groups to add this player to
        @param collision_sprites: Sprites to check for collision against
        """
        super().__init__(groups)

        # Animation attributes
        self.animation_state = constant.ANIMATION_STATE_IDLE
        self.direction = constant.DIRECTION_DOWN
        self.frame_index = 0
        self.frames = self.load_images()
        self.image = self.frames[self.animation_state][self.direction][0]
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(
            -config.PLAYER_HITBOX_OFFSET_X, -config.PLAYER_HITBOX_OFFSET_Y
        )

        # Movement attributes
        self.direction_vector = pygame.Vector2()
        self.speed = config.PLAYER_SPEED
        self.collision_sprites = collision_sprites
        self.walk_sound = pygame.mixer.Sound(constant.WALK_SOUND)
        self.walk_sound.set_volume(config.WALK_VOLUME)

        # Health system
        self.max_health = config.PLAYER_MAX_HEALTH
        self.health = self.max_health
        self.max_shield = config.PLAYER_MAX_SHIELD
        self.shield = self.max_shield
        self.shield_regen_rate = config.PLAYER_SHIELD_REGEN_RATE
        self.shield_regen_delay = config.PLAYER_SHIELD_REGEN_DELAY
        self.last_hit_time = 0
        self.invulnerable = False
        self.invulnerable_duration = config.PLAYER_INVULNERABLE_DURATION
        self.invulnerable_time = 0
        self.hit_sound = pygame.mixer.Sound(constant.HIT_SOUND)
        self.hit_sound.set_volume(config.HIT_SOUND_VOLUME)

        # Death state
        self.is_dying = False
        self.death_complete = False

    def load_images(self):
        """
        Load all player animation images from the folder structure and scale them.

        @return: Dictionary of animation frames organized by state and direction
        """
        frames = {
            constant.ANIMATION_STATE_IDLE: {
                constant.DIRECTION_DOWN: [],
                constant.DIRECTION_DOWN_LEFT: [],
                constant.DIRECTION_DOWN_RIGHT: [],
                constant.DIRECTION_UP: [],
                constant.DIRECTION_UP_LEFT: [],
                constant.DIRECTION_UP_RIGHT: [],
            },
            constant.ANIMATION_STATE_RUN: {
                constant.DIRECTION_DOWN: [],
                constant.DIRECTION_DOWN_LEFT: [],
                constant.DIRECTION_DOWN_RIGHT: [],
                constant.DIRECTION_UP: [],
                constant.DIRECTION_UP_LEFT: [],
                constant.DIRECTION_UP_RIGHT: [],
            },
            constant.ANIMATION_STATE_DEATH: {
                constant.DIRECTION_DOWN: [],
                constant.DIRECTION_DOWN_LEFT: [],
                constant.DIRECTION_DOWN_RIGHT: [],
                constant.DIRECTION_UP: [],
                constant.DIRECTION_UP_LEFT: [],
                constant.DIRECTION_UP_RIGHT: [],
            },
        }

        for state in frames.keys():
            state_path = join(constant.PLAYER_IMAGE_PATH, state)

            for direction in frames[state].keys():
                direction_path = join(state_path, direction)

                file_names = []
                for _, _, files in walk(direction_path):
                    file_names = [
                        f for f in files if f.endswith(constant.FILE_EXTENSION_PNG)
                    ]
                    break

                file_names.sort(key=lambda name: int(name.split(".")[0]))

                scale_factor = config.PLAYER_SCALE_FACTOR
                for file_name in file_names:
                    full_path = join(direction_path, file_name)
                    surf = pygame.image.load(full_path).convert_alpha()

                    orig_width, orig_height = surf.get_size()
                    new_width = int(orig_width * scale_factor)
                    new_height = int(orig_height * scale_factor)
                    surf = pygame.transform.scale(surf, (new_width, new_height))

                    frames[state][direction].append(surf)

        return frames

    def input(self):
        """
        Process keyboard input for player movement.
        """
        if self.is_dying:
            return

        keys = pygame.key.get_pressed()

        # Get horizontal input (right - left)
        self.direction_vector.x = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )

        # Get vertical input (down - up)
        self.direction_vector.y = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (
            keys[pygame.K_UP] or keys[pygame.K_w]
        )

        if self.direction_vector:
            # Play walking sound if moving
            if not pygame.mixer.get_busy() or not self.walk_sound.get_num_channels():
                self.walk_sound.play()

            # Normalize vector to ensure diagonal movement isn't faster
            self.direction_vector = self.direction_vector.normalize()
            self.animation_state = constant.ANIMATION_STATE_RUN
        else:
            # Stop walking sound if not moving
            self.walk_sound.stop()
            self.animation_state = constant.ANIMATION_STATE_IDLE

    def determine_direction(self):
        """
        Determine the visual direction based on movement vector.
        Sets self.direction to one of: down, down-left, down-right, up, up-left, up-right
        """
        if self.direction_vector.length() == 0:
            return

        x, y = self.direction_vector

        # Determine direction based on movement vector
        if y < 0:  # Moving upward
            if x < -0.3:  # Left component
                self.direction = constant.DIRECTION_UP_LEFT
            elif x > 0.3:  # Right component
                self.direction = constant.DIRECTION_UP_RIGHT
            else:  # Primarily vertical upward
                self.direction = constant.DIRECTION_UP
        else:  # Moving downward or level
            if x < -0.3:  # Left component
                self.direction = constant.DIRECTION_DOWN_LEFT
            elif x > 0.3:  # Right component
                self.direction = constant.DIRECTION_DOWN_RIGHT
            else:  # Primarily vertical downward
                self.direction = constant.DIRECTION_DOWN

    def move(self, dt):
        """
        Move the player based on input direction and handle collisions.

        @param dt: Delta time for frame-rate independent movement
        """
        if self.is_dying:
            return

        # Move horizontally and check collisions
        self.hitbox_rect.x += self.direction_vector.x * self.speed * dt
        self.collision("horizontal")

        # Move vertically and check collisions
        self.hitbox_rect.y += self.direction_vector.y * self.speed * dt
        self.collision("vertical")

        # Update the visual rectangle to match the hitbox
        self.rect.center = self.hitbox_rect.center

    def collision(self, direction):
        """
        Check and resolve collisions with obstacles.

        @param direction: Direction of movement ('horizontal' or 'vertical')
        """
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if direction == "horizontal":
                    if self.direction_vector.x > 0:  # Moving right
                        self.hitbox_rect.right = sprite.rect.left
                    if self.direction_vector.x < 0:  # Moving left
                        self.hitbox_rect.left = sprite.rect.right
                else:  # Vertical collision
                    if self.direction_vector.y < 0:  # Moving up
                        self.hitbox_rect.top = sprite.rect.bottom
                    if self.direction_vector.y > 0:  # Moving down
                        self.hitbox_rect.bottom = sprite.rect.top

    def animate(self, dt):
        """
        Update player animation based on movement direction.

        @param dt: Delta time for frame-rate independent animation
        """
        if not self.is_dying:
            self.determine_direction()

        animation = self.frames[self.animation_state][self.direction]
        self.frame_index += config.PLAYER_ANIMATION_SPEED * dt

        # Handle death animation specially
        if self.animation_state == constant.ANIMATION_STATE_DEATH:
            if self.frame_index >= len(animation):
                self.frame_index = len(animation) - 1
                self.death_complete = True
            else:
                self.frame_index = min(self.frame_index, len(animation) - 1)
        else:
            # Loop normal animations
            self.frame_index = self.frame_index % len(animation)

        # Update current frame
        frame_idx = int(self.frame_index)
        if frame_idx < len(animation):
            self.image = animation[frame_idx]

        # Flash the player when invulnerable
        if self.invulnerable and pygame.time.get_ticks() % 200 < 100:
            self.image.set_alpha(config.FRAME_ALPHA_INVULNERABLE)
        else:
            self.image.set_alpha(config.FRAME_ALPHA_NORMAL)

    def take_damage(self, damage):
        """
        Handle player taking damage, affecting shield first, then health.

        @param damage: Amount of damage to take
        @return: True if player took damage, False if invulnerable
        """
        current_time = pygame.time.get_ticks()

        if self.invulnerable or self.is_dying:
            return False

        self.hit_sound.play()

        # Apply damage to shield first
        if self.shield > 0:
            if damage <= self.shield:
                self.shield -= damage
                damage = 0
            else:
                damage -= self.shield
                self.shield = 0

        # Apply remaining damage to health
        if damage > 0:
            self.health -= damage

        # Make player invulnerable briefly
        self.invulnerable = True
        self.invulnerable_time = current_time
        self.last_hit_time = current_time

        # Start death if health depleted
        if self.health <= 0:
            self.start_death_animation()
            return False

        return True

    def start_death_animation(self):
        """
        Start the death animation sequence.
        """
        self.is_dying = True
        self.animation_state = constant.ANIMATION_STATE_DEATH
        self.frame_index = 0
        self.death_complete = False
        self.direction_vector = pygame.Vector2(0, 0)

    def regenerate_shield(self):
        """
        Regenerate shield over time if not recently hit.
        """
        if self.is_dying:
            return

        current_time = pygame.time.get_ticks()

        # Check if enough time has passed since last hit
        if current_time - self.last_hit_time >= self.shield_regen_delay:
            # Regenerate shield if not at max
            if self.shield < self.max_shield:
                self.shield = min(self.shield + self.shield_regen_rate, self.max_shield)

    def check_invulnerability(self):
        """
        Check and update player invulnerability status.
        """
        if self.invulnerable:
            current_time = pygame.time.get_ticks()
            if current_time - self.invulnerable_time >= self.invulnerable_duration:
                self.invulnerable = False
                self.image.set_alpha(config.FRAME_ALPHA_NORMAL)

    def is_alive(self):
        """
        Check if the player is still alive.

        @return: True if player has health remaining, False otherwise
        """
        return self.health > 0 and not self.death_complete

    def create_walking_particles(self):
        """
        Create dust particles behind player while walking.
        """
        if self.is_dying or self.direction_vector.length() == 0:
            return

        # Track footstep alternation for more realistic patterns
        if not hasattr(self, "footstep_counter"):
            self.footstep_counter = 0

        # Determine if this is a frame where we should emit particles
        # Base chance is 20% but we'll add variation
        spawn_chance = 0.2

        if random.random() < spawn_chance:
            # Alternate between left and right foot patterns
            self.footstep_counter += 1
            is_left_foot = self.footstep_counter % 2 == 0
            foot_offset = 5 if is_left_foot else -5

            # Get the first group the player belongs to
            all_sprites_group = self.groups()[0]

            # Create a small cluster of particles (2-4)
            num_particles = random.randint(2, 4)

            for i in range(num_particles):
                # Base position behind player's feet, with side-to-side alternation
                offset_x = -self.direction_vector.x * 10
                offset_y = -self.direction_vector.y * 3 + 12

                # Add side offset based on which "foot" is active
                perpendicular_x = -self.direction_vector.y * foot_offset * 0.3
                perpendicular_y = self.direction_vector.x * foot_offset * 0.3

                # Add randomization that follows direction of movement
                rand_along = random.uniform(-2, 4)
                rand_perp = random.uniform(-6, 6)

                final_x = (
                    offset_x
                    + perpendicular_x
                    + (self.direction_vector.x * rand_along)
                    + (-self.direction_vector.y * rand_perp)
                )
                final_y = (
                    offset_y
                    + perpendicular_y
                    + (self.direction_vector.y * rand_along)
                    + (self.direction_vector.x * rand_perp)
                )

                particle_pos = pygame.Vector2(self.rect.midbottom) + pygame.Vector2(
                    final_x, final_y
                )

                # Create darker particles for main cluster
                gray_value = random.randint(60, 120)
                dust_color = (gray_value, gray_value, gray_value)

                # Vary particle properties based on position in cluster
                size_min = 1 if i > 0 else 2
                size_max = 4 if i > 0 else 5

                # Closer particles move slower and last shorter time
                distance_factor = 0.2 + (i * 0.1)

                Particle(
                    particle_pos,
                    [all_sprites_group],
                    color=dust_color,
                    size_range=(size_min, size_max),
                    life_range=(100 + i * 30, 200 + i * 50),
                    speed_range=(0.01 * distance_factor, 0.08 * distance_factor),
                )

    def update(self, dt):
        """
        Update player state for the current frame.

        @param dt: Delta time for frame-rate independent updates
        """
        self.input()
        self.move(dt)
        self.animate(dt)
        self.create_walking_particles()
        self.regenerate_shield()
        self.check_invulnerability()


class Particle(pygame.sprite.Sprite):
    """
    Small particle effect that fades over time.
    Used for footsteps, dust, etc.
    """

    def __init__(
        self,
        pos,
        groups,
        color=(255, 255, 255),
        size_range=(1, 3),
        life_range=(200, 400),
        speed_range=(0.2, 1.0),
    ):
        """
        Initialize a particle.

        @param pos: Position tuple (x, y)
        @param groups: Sprite groups to add this particle to
        @param color: Base color of the particle (RGB tuple)
        @param size_range: Range of possible particle sizes (min, max)
        @param life_range: Range of possible lifetimes in ms (min, max)
        @param speed_range: Range of possible movement speeds (min, max)
        """
        super().__init__(groups)

        # Visual properties
        self.size = random.randint(size_range[0], size_range[1])
        self.color = color
        self.alpha = 255

        # Create the surface for this particle
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(self.color)
        self.image.set_alpha(self.alpha)
        self.rect = self.image.get_rect(center=pos)

        # Movement and lifetime
        self.pos = pygame.Vector2(pos)
        speed = random.uniform(speed_range[0], speed_range[1])
        angle = random.uniform(0, 2 * math.pi)
        self.velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed

        self.lifetime = random.randint(life_range[0], life_range[1])
        self.spawn_time = pygame.time.get_ticks()
        self.fade_start_pct = 0.6  # Start fading when 60% of life is done

    def update(self, dt):
        """
        Update particle position, opacity, and lifetime.

        @param dt: Delta time for frame-rate independent movement
        """
        # Move the particle
        self.pos += self.velocity * dt
        self.rect.center = tuple(self.pos)

        # Handle fading and lifetime
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.spawn_time

        # Kill if lifetime expired
        if elapsed >= self.lifetime:
            self.kill()
            return

        # Fade out over time
        if elapsed > self.lifetime * self.fade_start_pct:
            remaining_life = self.lifetime - elapsed
            fade_period = self.lifetime * (1 - self.fade_start_pct)
            self.alpha = int(255 * (remaining_life / fade_period))
            self.image.set_alpha(self.alpha)
