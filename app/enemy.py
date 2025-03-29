"""
Enemy implementations with animation system and combat mechanics.
"""

import pygame
from os.path import join
from os import walk
import random
import math
import constant
import config


class BaseEnemy(pygame.sprite.Sprite):
    """
    Base class for all enemy types with animation system and health.

    Provides common functionality for all enemy types including
    movement, animation, combat, and health management.
    """

    def __init__(
        self,
        pos,
        frames,
        groups,
        player,
        collision_sprites,
        enemy_type,
        speed=None,
        hitbox_offset=None,
        damage=None,
        attack_range=None,
        max_health=None,
    ):
        """
        Initialize an enemy sprite.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param enemy_type: Type of enemy (string identifier)
        @param speed: Movement speed of the enemy (optional)
        @param hitbox_offset: Tuple for hitbox size reduction (x, y) (optional)
        @param damage: Damage done when attacking the player (optional)
        @param attack_range: Attack range in pixels (optional)
        @param max_health: Maximum health of the enemy (optional)
        """
        super().__init__(groups)
        self.player = player
        self.enemy_type = enemy_type

        # Animation attributes
        self.frames = frames
        self.frame_index = 0
        self.animation_speed = config.ENEMY_ANIMATION_SPEED
        self.state = constant.ANIMATION_STATE_IDLE
        self.direction = constant.DIRECTION_DOWN
        self.previous_state = constant.ANIMATION_STATE_IDLE

        # Initialize sprite image and rect
        self.image = self.frames[self.state][self.direction][0]
        self.rect = self.image.get_frect(center=pos)

        # Hitbox setup
        scale = config.ENEMY_SCALE_FACTOR
        self.hitbox_offset_x = (
            config.ENEMY_HITBOX_OFFSET_X if hitbox_offset is None else hitbox_offset[0]
        ) * scale
        self.hitbox_offset_y = (
            config.ENEMY_HITBOX_OFFSET_Y if hitbox_offset is None else hitbox_offset[1]
        ) * scale
        self.hitbox_rect = self.rect.inflate(
            -self.hitbox_offset_x, -self.hitbox_offset_y
        )

        # Movement attributes
        self.collision_sprites = collision_sprites
        self.move_direction = pygame.Vector2()
        self.speed = config.ENEMY_SPEED if speed is None else speed

        # Health and damage attributes
        self.max_health = config.ENEMY_MAX_HEALTH if max_health is None else max_health
        self.health = self.max_health
        self.invulnerable = False
        self.invulnerable_time = 0
        self.invulnerable_duration = config.ENEMY_INVULNERABLE_DURATION

        # State flags
        self.is_dying = False
        self.hurt = False
        self.attacking = False
        self.death_animation_complete = False
        self.death_time = 0
        self.death_duration = config.ENEMY_DEATH_DURATION

        # Combat attributes
        self.damage = config.ENEMY_DAMAGE if damage is None else damage
        self.attack_range = (
            config.ENEMY_ATTACK_RANGE if attack_range is None else attack_range
        ) * scale
        self.attack_cooldown = config.ENEMY_ATTACK_COOLDOWN
        self.last_attack_time = 0
        self.distance_to_player = 0

        # Teleport tracking attributes
        self.time_out_of_range = 0
        self.teleport_timer = 0
        self.teleporting = False
        self.teleport_flash_time = 0
        self.showing_teleport_effect = False

    def animate(self, dt):
        """
        Update enemy animation frames based on current state and direction.

        @param dt: Delta time for frame-rate independent animation
        """
        animation = self.frames[self.state][self.direction]

        # Skip animation update if death animation is complete
        if (
            self.state == constant.ANIMATION_STATE_DEATH
            and self.death_animation_complete
        ):
            pass
        else:
            self.frame_index += self.animation_speed * dt

        # Handle different animation state logic
        if self.state == constant.ANIMATION_STATE_DEATH:
            # Death animation should stop at the last frame
            if self.frame_index >= len(animation):
                self.frame_index = len(animation) - 1
                self.death_animation_complete = True
                if self.death_time == 0:
                    self.death_time = pygame.time.get_ticks()
        elif self.state == constant.ANIMATION_STATE_HURT:
            # After hurt animation completes, return to previous state
            if self.frame_index >= len(animation):
                self.hurt = False
                self.state = (
                    self.previous_state
                    if self.previous_state != constant.ANIMATION_STATE_IDLE
                    else constant.ANIMATION_STATE_RUN
                )
                self.frame_index = 0
        elif self.state == constant.ANIMATION_STATE_ATTACK:
            # After attack animation completes, determine next state
            if self.frame_index >= len(animation):
                self.attacking = False
                self.determine_state()
        else:
            # Loop normal animations
            self.frame_index = self.frame_index % len(animation)

        # Update current frame
        frame_idx = min(int(self.frame_index), len(animation) - 1)
        self.image = animation[frame_idx]

    def determine_state(self):
        """
        Determine the appropriate state based on player distance.
        Used after attack animations complete.
        """
        _, distance = self.get_direction_to_player()

        if distance <= self.attack_range:
            self.state = constant.ANIMATION_STATE_ATTACK
            self.attacking = True
            self.frame_index = 0
        else:
            self.state = constant.ANIMATION_STATE_RUN
            self.frame_index = 0

    def get_direction_to_player(self):
        """
        Get the direction vector and determine the visual direction.

        @return: Normalized direction vector to player, distance
        """
        player_pos = pygame.Vector2(self.player.rect.center)
        enemy_pos = pygame.Vector2(self.rect.center)

        vector_to_player = player_pos - enemy_pos
        distance = vector_to_player.length()
        self.distance_to_player = distance  # Store the distance for teleport check

        # Get normalized direction if player is not at same position
        if distance > 0:
            normalized_direction = vector_to_player.normalize()
        else:
            normalized_direction = pygame.Vector2(0, 0)

        # Set direction based on movement vector
        if abs(vector_to_player.x) > abs(vector_to_player.y):
            self.direction = (
                constant.DIRECTION_RIGHT
                if vector_to_player.x > 0
                else constant.DIRECTION_LEFT
            )
        else:
            self.direction = (
                constant.DIRECTION_DOWN
                if vector_to_player.y > 0
                else constant.DIRECTION_UP
            )

        return normalized_direction, distance

    def move(self, dt):
        """
        Move toward the player and handle collisions.

        @param dt: Delta time for frame-rate independent movement
        """
        # Don't move if attacking or dying
        if self.state in [
            constant.ANIMATION_STATE_ATTACK,
            constant.ANIMATION_STATE_DEATH,
        ]:
            return

        normalized_direction, distance = self.get_direction_to_player()

        # Switch to attack state if in range
        if distance <= self.attack_range and not self.hurt:
            self.previous_state = self.state
            self.state = constant.ANIMATION_STATE_ATTACK
            self.attacking = True
            self.frame_index = 0
            self.move_direction = pygame.Vector2(0, 0)
        else:
            # Update movement state and direction
            if not self.hurt:
                self.state = constant.ANIMATION_STATE_RUN
            self.move_direction = normalized_direction

            # Apply movement and check collisions
            self.hitbox_rect.x += self.move_direction.x * self.speed * dt
            self.collision("horizontal")
            self.hitbox_rect.y += self.move_direction.y * self.speed * dt
            self.collision("vertical")
            self.rect.center = self.hitbox_rect.center

    def collision(self, direction):
        """
        Check and resolve collisions with obstacles.

        @param direction: Direction of movement ('horizontal' or 'vertical')
        """
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if direction == "horizontal":
                    if self.move_direction.x > 0:  # Moving right
                        self.hitbox_rect.right = sprite.rect.left
                    if self.move_direction.x < 0:  # Moving left
                        self.hitbox_rect.left = sprite.rect.right
                else:  # Vertical collision
                    if self.move_direction.y < 0:  # Moving up
                        self.hitbox_rect.top = sprite.rect.bottom
                    if self.move_direction.y > 0:  # Moving down
                        self.hitbox_rect.bottom = sprite.rect.top

    def take_damage(self, damage):
        """
        Handle enemy taking damage.

        @param damage: Amount of damage to take
        @return: True if enemy died from this damage, False otherwise
        """
        if self.invulnerable or self.is_dying:
            return False

        self.health -= damage
        self.invulnerable = True
        self.invulnerable_time = pygame.time.get_ticks()

        if self.health <= 0:
            self.destroy()
            return True
        else:
            # Transition to hurt state
            self.previous_state = self.state
            self.state = constant.ANIMATION_STATE_HURT
            self.hurt = True
            self.frame_index = 0
            return False

    def check_invulnerability(self):
        """
        Check and update enemy invulnerability status.
        """
        if self.invulnerable:
            current_time = pygame.time.get_ticks()
            if current_time - self.invulnerable_time >= self.invulnerable_duration:
                self.invulnerable = False

    def destroy(self):
        """
        Start enemy death sequence.
        """
        if not self.is_dying:
            self.is_dying = True
            self.state = constant.ANIMATION_STATE_DEATH
            self.frame_index = 0
            self.death_animation_complete = False
            self.death_time = 0

    def death_timer(self):
        """
        Check if it's time to remove the enemy after death animation.
        Only starts counting after the death animation is complete.
        """
        if self.is_dying and self.death_animation_complete and self.death_time > 0:
            current_time = pygame.time.get_ticks()
            if current_time - self.death_time >= self.death_duration:
                self.kill()

    def attack(self):
        """
        Attack the player if in range and cooldown has expired.

        @return: True if attack was successful, False otherwise
        """
        current_time = pygame.time.get_ticks()

        if current_time - self.last_attack_time < self.attack_cooldown:
            return False

        # Check if we're in the middle of the attack animation
        if (
            self.state == constant.ANIMATION_STATE_ATTACK
            and int(self.frame_index)
            == len(self.frames[constant.ANIMATION_STATE_ATTACK][self.direction]) // 2
        ):
            player_pos = pygame.Vector2(self.player.rect.center)
            enemy_pos = pygame.Vector2(self.rect.center)
            distance = (player_pos - enemy_pos).length()

            # Only damage player if in range
            if distance <= self.attack_range:
                if self.player.take_damage(self.damage):
                    self.last_attack_time = current_time
                    return True

        return False

    def check_teleport_needed(self, dt):
        """
        Check if enemy is too far from player and needs to teleport.

        @param dt: Delta time for frame-rate independent timing
        """
        if self.is_dying or self.teleporting:
            return

        current_time = pygame.time.get_ticks()

        # Check distance to player
        if self.distance_to_player > config.ENEMY_MAX_DISTANCE:
            # Enemy is out of range
            if self.time_out_of_range == 0:
                # Start tracking time
                self.time_out_of_range = current_time
            elif current_time - self.time_out_of_range >= config.ENEMY_TELEPORT_DELAY:
                # Time to teleport
                self.teleport_to_player()
        else:
            # Enemy is in range, reset timer
            self.time_out_of_range = 0

    def teleport_to_player(self):
        """
        Teleport the enemy to a position near the player.
        """
        if self.is_dying:
            return

        self.teleporting = True
        self.teleport_flash_time = pygame.time.get_ticks()
        self.showing_teleport_effect = True

        # Determine new position near player
        angle = random.uniform(0, 2 * math.pi)  # Random angle
        distance = random.uniform(
            config.ENEMY_TELEPORT_MIN_DISTANCE, config.ENEMY_TELEPORT_MAX_DISTANCE
        )

        # Calculate new position
        offset_x = math.cos(angle) * distance
        offset_y = math.sin(angle) * distance
        new_pos = (
            self.player.rect.centerx + offset_x,
            self.player.rect.centery + offset_y,
        )

        # Update position
        self.rect.center = new_pos
        self.hitbox_rect.center = new_pos

        # Reset timer
        self.time_out_of_range = 0

    def update_teleport_effects(self):
        """
        Update visual effects for teleportation.
        """
        if self.showing_teleport_effect:
            current_time = pygame.time.get_ticks()

            # Flash the enemy during teleport
            if current_time - self.teleport_flash_time >= 200:
                self.showing_teleport_effect = False
                self.teleporting = False
                # Reset alpha to fully opaque when done flashing
                self.image.set_alpha(255)
            else:
                # Make the enemy flash during teleport
                flash_alpha = 128 + int(127 * math.sin(current_time * 0.05))
                self.image.set_alpha(flash_alpha)

    def update(self, dt):
        """
        Update enemy state for the current frame.

        @param dt: Delta time for frame-rate independent updates
        """
        self.check_invulnerability()

        # Update teleport effects if active
        if self.teleporting:
            self.update_teleport_effects()
        else:
            # Make sure alpha is reset if not teleporting
            self.image.set_alpha(255)

        if self.is_dying:
            self.animate(dt)
            self.death_timer()
        else:
            # Check if teleport is needed before moving
            self.check_teleport_needed(dt)

            if not self.teleporting:
                self.move(dt)
                self.animate(dt)

                if self.state == constant.ANIMATION_STATE_ATTACK:
                    self.attack()


class EnemyLoader:
    """
    Utility class to load enemy frame animations.

    Loads and processes enemy animation frames from the file system.
    """

    @staticmethod
    def load_enemy_frames():
        """
        Load all enemy animation frames from the file structure.

        @return: Dictionary of enemy types to animation frames
        """
        enemy_frames = {}
        enemy_types = list(walk(constant.ENEMY_IMAGE_PATH))[0][1]

        for enemy_type in enemy_types:
            enemy_path = join(constant.ENEMY_IMAGE_PATH, enemy_type)

            # Initialize frames dictionary for this enemy type
            enemy_frames[enemy_type] = {
                constant.ANIMATION_STATE_IDLE: {
                    constant.DIRECTION_UP: [],
                    constant.DIRECTION_DOWN: [],
                    constant.DIRECTION_LEFT: [],
                    constant.DIRECTION_RIGHT: [],
                },
                constant.ANIMATION_STATE_RUN: {
                    constant.DIRECTION_UP: [],
                    constant.DIRECTION_DOWN: [],
                    constant.DIRECTION_LEFT: [],
                    constant.DIRECTION_RIGHT: [],
                },
                constant.ANIMATION_STATE_ATTACK: {
                    constant.DIRECTION_UP: [],
                    constant.DIRECTION_DOWN: [],
                    constant.DIRECTION_LEFT: [],
                    constant.DIRECTION_RIGHT: [],
                },
                constant.ANIMATION_STATE_HURT: {
                    constant.DIRECTION_UP: [],
                    constant.DIRECTION_DOWN: [],
                    constant.DIRECTION_LEFT: [],
                    constant.DIRECTION_RIGHT: [],
                },
                constant.ANIMATION_STATE_DEATH: {
                    constant.DIRECTION_UP: [],
                    constant.DIRECTION_DOWN: [],
                    constant.DIRECTION_LEFT: [],
                    constant.DIRECTION_RIGHT: [],
                },
            }

            # Load frames for each state and direction
            states = list(walk(enemy_path))[0][1]
            for state in states:
                state_path = join(enemy_path, state)
                directions = list(walk(state_path))[0][1]

                for direction in directions:
                    direction_path = join(state_path, direction)
                    file_names = []

                    # Get all PNG files
                    for _, _, files in walk(direction_path):
                        file_names = [
                            f for f in files if f.endswith(constant.FILE_EXTENSION_PNG)
                        ]
                        break

                    # Sort by frame number
                    file_names.sort(key=lambda x: int(x.split(".")[0]))
                    scale_factor = config.ENEMY_SCALE_FACTOR

                    # Load and scale each frame
                    for file_name in file_names:
                        img_path = join(direction_path, file_name)
                        img = pygame.image.load(img_path).convert_alpha()

                        orig_width, orig_height = img.get_size()
                        new_width = int(orig_width * scale_factor)
                        new_height = int(orig_height * scale_factor)
                        img = pygame.transform.scale(img, (new_width, new_height))

                        enemy_frames[enemy_type][state][direction].append(img)

        return enemy_frames


# Enemy type implementations
class BlueOrc(BaseEnemy):
    """
    Blue Orc enemy - balanced stats.
    """

    def __init__(
        self, pos, frames, groups, player, collision_sprites, death_frames=None
    ):
        """
        Initialize Blue Orc enemy.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param death_frames: Unused parameter for compatibility
        """
        speed = config.ENEMY_SPEED * config.BLUE_ORC_SPEED_MULTIPLIER
        hitbox_offset = (24, 40)
        damage = config.ENEMY_DAMAGE * config.BLUE_ORC_DAMAGE_MULTIPLIER
        attack_range = config.ENEMY_ATTACK_RANGE * config.BLUE_ORC_RANGE_MULTIPLIER
        max_health = config.BLUE_ORC_MAX_HEALTH

        super().__init__(
            pos,
            frames,
            groups,
            player,
            collision_sprites,
            constant.ENEMY_BLUE_ORC,
            speed,
            hitbox_offset,
            damage,
            attack_range,
            max_health,
        )


class BluePlant(BaseEnemy):
    """
    Blue Plant enemy - slow with ranged attacks.
    """

    def __init__(
        self, pos, frames, groups, player, collision_sprites, death_frames=None
    ):
        """
        Initialize Blue Plant enemy.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param death_frames: Unused parameter for compatibility
        """
        speed = config.ENEMY_SPEED * config.BLUE_PLANT_SPEED_MULTIPLIER
        hitbox_offset = (24, 30)
        damage = config.ENEMY_DAMAGE * config.BLUE_PLANT_DAMAGE_MULTIPLIER
        attack_range = config.ENEMY_ATTACK_RANGE * config.BLUE_PLANT_RANGE_MULTIPLIER
        max_health = config.BLUE_PLANT_MAX_HEALTH

        super().__init__(
            pos,
            frames,
            groups,
            player,
            collision_sprites,
            constant.ENEMY_BLUE_PLANT,
            speed,
            hitbox_offset,
            damage,
            attack_range,
            max_health,
        )


class GreenOrc(BaseEnemy):
    """
    Green Orc enemy - faster but weaker.
    """

    def __init__(
        self, pos, frames, groups, player, collision_sprites, death_frames=None
    ):
        """
        Initialize Green Orc enemy.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param death_frames: Unused parameter for compatibility
        """
        speed = config.ENEMY_SPEED * config.GREEN_ORC_SPEED_MULTIPLIER
        hitbox_offset = (24, 40)
        damage = config.ENEMY_DAMAGE * config.GREEN_ORC_DAMAGE_MULTIPLIER
        attack_range = config.ENEMY_ATTACK_RANGE * config.GREEN_ORC_RANGE_MULTIPLIER
        max_health = config.GREEN_ORC_MAX_HEALTH

        super().__init__(
            pos,
            frames,
            groups,
            player,
            collision_sprites,
            constant.ENEMY_GREEN_ORC,
            speed,
            hitbox_offset,
            damage,
            attack_range,
            max_health,
        )


class MagmaSlime(BaseEnemy):
    """
    Magma Slime enemy - slow but powerful.
    """

    def __init__(
        self, pos, frames, groups, player, collision_sprites, death_frames=None
    ):
        """
        Initialize Magma Slime enemy.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param death_frames: Unused parameter for compatibility
        """
        speed = config.ENEMY_SPEED * config.MAGMA_SLIME_SPEED_MULTIPLIER
        hitbox_offset = (20, 20)
        damage = config.ENEMY_DAMAGE * config.MAGMA_SLIME_DAMAGE_MULTIPLIER
        attack_range = config.ENEMY_ATTACK_RANGE * config.MAGMA_SLIME_RANGE_MULTIPLIER
        max_health = config.MAGMA_SLIME_MAX_HEALTH

        super().__init__(
            pos,
            frames,
            groups,
            player,
            collision_sprites,
            constant.ENEMY_MAGMA_SLIME,
            speed,
            hitbox_offset,
            damage,
            attack_range,
            max_health,
        )


class PurplePlant(BaseEnemy):
    """
    Purple Plant enemy - slow with ranged poisonous attacks.
    """

    def __init__(
        self, pos, frames, groups, player, collision_sprites, death_frames=None
    ):
        """
        Initialize Purple Plant enemy.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param death_frames: Unused parameter for compatibility
        """
        speed = config.ENEMY_SPEED * config.PURPLE_PLANT_SPEED_MULTIPLIER
        hitbox_offset = (24, 30)
        damage = config.ENEMY_DAMAGE * config.PURPLE_PLANT_DAMAGE_MULTIPLIER
        attack_range = config.ENEMY_ATTACK_RANGE * config.PURPLE_PLANT_RANGE_MULTIPLIER
        max_health = config.PURPLE_PLANT_MAX_HEALTH

        super().__init__(
            pos,
            frames,
            groups,
            player,
            collision_sprites,
            constant.ENEMY_PURPLE_PLANT,
            speed,
            hitbox_offset,
            damage,
            attack_range,
            max_health,
        )


class RedPlant(BaseEnemy):
    """
    Red Plant enemy - slow with powerful ranged attacks.
    """

    def __init__(
        self, pos, frames, groups, player, collision_sprites, death_frames=None
    ):
        """
        Initialize Red Plant enemy.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param death_frames: Unused parameter for compatibility
        """
        speed = config.ENEMY_SPEED * config.RED_PLANT_SPEED_MULTIPLIER
        hitbox_offset = (24, 30)
        damage = config.ENEMY_DAMAGE * config.RED_PLANT_DAMAGE_MULTIPLIER
        attack_range = config.ENEMY_ATTACK_RANGE * config.RED_PLANT_RANGE_MULTIPLIER
        max_health = config.RED_PLANT_MAX_HEALTH

        super().__init__(
            pos,
            frames,
            groups,
            player,
            collision_sprites,
            constant.ENEMY_RED_PLANT,
            speed,
            hitbox_offset,
            damage,
            attack_range,
            max_health,
        )


class ToxicSlime(BaseEnemy):
    """
    Toxic Slime enemy - average speed with poisonous attacks.
    """

    def __init__(
        self, pos, frames, groups, player, collision_sprites, death_frames=None
    ):
        """
        Initialize Toxic Slime enemy.

        @param pos: Initial position tuple (x, y)
        @param frames: Dictionary of animation frames
        @param groups: Sprite groups to add this enemy to
        @param player: Player object to target
        @param collision_sprites: Sprites to check for collision against
        @param death_frames: Unused parameter for compatibility
        """
        speed = config.ENEMY_SPEED * config.TOXIC_SLIME_SPEED_MULTIPLIER
        hitbox_offset = (20, 20)
        damage = config.ENEMY_DAMAGE * config.TOXIC_SLIME_DAMAGE_MULTIPLIER
        attack_range = config.ENEMY_ATTACK_RANGE * config.TOXIC_SLIME_RANGE_MULTIPLIER
        max_health = config.TOXIC_SLIME_MAX_HEALTH

        super().__init__(
            pos,
            frames,
            groups,
            player,
            collision_sprites,
            constant.ENEMY_TOXIC_SLIME,
            speed,
            hitbox_offset,
            damage,
            attack_range,
            max_health,
        )
