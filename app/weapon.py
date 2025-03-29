"""
Weapon implementation for the game with multiple weapon types.
"""

import pygame
import math
from math import atan2, degrees, radians, cos, sin
from os import walk
from os.path import join
import constant
import config


class Weapon:
    """
    Base class for all weapons in the game.

    Provides common functionality for all weapon types including
    cooldown timers, damage calculation, and basic properties.
    """

    def __init__(self, player, groups):
        """
        Initialize the weapon.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        """
        self.player = player
        self.groups = groups
        self.all_sprites = groups[0]
        self.bullet_sprites = groups[1]

        self.can_shoot = True
        self.shoot_time = 0
        self.cooldown = 0
        self.bullet_surf = None
        self.bullet_speed = 0
        self.bullet_lifetime = 0
        self.bullet_damage = 0
        self.scale = 1.0

        self.muzzleflash_frames = self.load_muzzleflash_frames()

        self.shoot_sound = pygame.mixer.Sound(constant.SHOOT_SOUND)
        self.shoot_sound.set_volume(config.SHOOT_VOLUME)
        self.gun = None
        self.weapon_type = constant.WEAPON_TYPE_SINGLE
        self.name = ""

    def gun_timer(self):
        """
        Handle weapon cooldown timer.
        """
        if not self.can_shoot:
            current_time = pygame.time.get_ticks()
            if current_time - self.shoot_time >= self.cooldown:
                self.can_shoot = True

    def shoot(self):
        """
        Base shoot method - should be overridden by specific weapons.
        """
        pass

    def create_gun(self, weapon_path):
        """
        Create a gun sprite for this weapon.

        @param weapon_path: Path to the weapon image folder
        """
        self.gun = Gun(self.player, self.all_sprites, weapon_path, self.scale)

    def remove_gun(self):
        """
        Remove the gun sprite from all groups.
        """
        if self.gun:
            self.gun.kill()
            self.gun = None

    def create_muzzle_flash(self, pos, direction):
        """
        Create a muzzle flash at the gun position.

        @param pos: Position to create the muzzle flash
        @param direction: Direction the gun is pointing
        """
        MuzzleFlash(pos, direction, self.muzzleflash_frames, [self.all_sprites])

    @staticmethod
    def load_explosion_frames():
        """
        Load explosion animation frames for explosive weapons.

        @return: List of explosion frames as pygame surfaces
        """
        explosion_frames = []
        explosion_path = constant.EXPLOSION_PATH

        # Get all files in the explosion directory
        file_name = []
        for _, _, files in walk(explosion_path):
            file_names = [f for f in files if f.endswith(constant.FILE_EXTENSION_PNG)]
            break

        # Sort files numerically
        file_names.sort(key=lambda name: int(name.split(".")[0]))

        # Load each frame
        for file_name in file_names:
            full_path = join(explosion_path, file_name)
            frame = pygame.image.load(full_path).convert_alpha()
            # Scale the explosion frames
            scaled_frame = pygame.transform.scale_by(frame, config.EXPLOSION_SCALE)
            explosion_frames.append(scaled_frame)

        return explosion_frames

    @staticmethod
    def load_muzzleflash_frames():
        """
        Load muzzle flash animation frames.

        @return: List of muzzle flash frames as pygame surfaces
        """
        muzzleflash_frames = []
        muzzleflash_path = constant.MUZZLEFLASH_PATH

        # Get all files in the muzzleflash directory
        file_names = []
        for _, _, files in walk(muzzleflash_path):
            file_names = [f for f in files if f.endswith(constant.FILE_EXTENSION_PNG)]
            break

        # Sort files numerically
        file_names.sort(key=lambda name: int(name.split(".")[0]))

        # Load each frame
        for file_name in file_names:
            full_path = join(muzzleflash_path, file_name)
            frame = pygame.image.load(full_path).convert_alpha()
            # Scale the muzzleflash frames
            scaled_frame = pygame.transform.scale_by(frame, config.MUZZLEFLASH_SCALE)
            muzzleflash_frames.append(scaled_frame)

        return muzzleflash_frames


class MuzzleFlash(pygame.sprite.Sprite):
    """
    Visual effect showing muzzle flash when a weapon is fired.
    """

    def __init__(self, pos, direction, frames, groups):
        """
        Initialize a muzzle flash animation.

        @param pos: Position tuple (x, y)
        @param direction: Direction vector for flash orientation
        @param frames: Animation frames for the flash
        @param groups: Sprite groups to add this flash to
        """
        super().__init__(groups)
        self.frames = frames
        self.direction = direction

        # Animation properties - make it fast
        self.frame_index = 0
        self.total_frames = len(frames)
        self.frame_duration = 30  # Milliseconds per frame (fast animation)
        self.next_frame_time = pygame.time.get_ticks() + self.frame_duration

        # Rotate the image to match the gun direction
        angle = math.degrees(math.atan2(direction.y, direction.x))
        self.image = pygame.transform.rotate(frames[0], -angle)
        self.rect = self.image.get_frect(center=pos)

    def update(self, dt):
        """
        Update muzzle flash animation.

        @param dt: Delta time (unused in this method)
        """
        current_time = pygame.time.get_ticks()
        if current_time >= self.next_frame_time:
            self.frame_index += 1
            if self.frame_index >= self.total_frames:
                self.kill()
                return

            # Rotate each frame to match direction
            angle = math.degrees(math.atan2(self.direction.y, self.direction.x))
            self.image = pygame.transform.rotate(self.frames[self.frame_index], -angle)
            self.next_frame_time = current_time + self.frame_duration


class Bullet(pygame.sprite.Sprite):
    """
    Bullet sprite that moves in a direction.

    Generic bullet class used by most weapons.
    """

    def __init__(
        self,
        surf,
        pos,
        direction,
        groups,
        speed,
        lifetime,
        damage=config.BULLET_DAMAGE,
        scale=1.0,
    ):
        """
        Initialize a bullet sprite.

        @param surf: Surface to use as bullet image
        @param pos: Initial position tuple (x, y)
        @param direction: Direction vector for bullet movement
        @param groups: Sprite groups to add this bullet to
        @param speed: Movement speed of the bullet
        @param lifetime: Lifetime of the bullet in milliseconds
        @param damage: Damage this bullet deals
        @param scale: Scale factor for the bullet size
        """
        super().__init__(groups)

        # Scale image if needed
        if scale != 1.0:
            orig_width, orig_height = surf.get_size()
            new_width = int(orig_width * scale)
            new_height = int(orig_height * scale)
            scaled_surf = pygame.transform.scale(surf, (new_width, new_height))
        else:
            scaled_surf = surf

        # Rotate the image to match the direction
        if direction.length() > 0:
            angle = math.degrees(math.atan2(direction.y, direction.x))
            self.image = pygame.transform.rotate(scaled_surf, -angle)
        else:
            self.image = scaled_surf

        self.rect = self.image.get_frect(center=pos)
        self.spawn_time = pygame.time.get_ticks()
        self.lifetime = lifetime
        self.direction = direction
        self.speed = speed
        self.damage = damage

    def update(self, dt):
        """
        Update bullet position and check lifetime.

        @param dt: Delta time for frame-rate independent movement
        """
        self.rect.center += self.direction * self.speed * dt

        # Kill bullet if lifetime expired
        if pygame.time.get_ticks() - self.spawn_time >= self.lifetime:
            self.kill()


class ExplosiveBullet(Bullet):
    """
    Explosive bullet that creates an explosion on impact or when lifetime expires.

    Used by rocket launchers and grenade launchers.
    """

    def __init__(
        self,
        surf,
        pos,
        frames,
        direction,
        groups,
        speed,
        lifetime,
        damage,
        explosion_radius,
        scale=1.0,
    ):
        """
        Initialize an explosive bullet.

        @param explosion_radius: Radius of explosion in pixels
        @param scale: Scale factor for the bullet size
        """
        super().__init__(surf, pos, direction, groups, speed, lifetime, damage, scale)
        self.frames = frames
        self.explosion_radius = explosion_radius
        self.has_exploded = False

        # Animation properties
        self.frame_index = 0
        self.total_frames = len(frames)
        # Increase frame duration for better visibility
        self.frame_duration = 80  # Milliseconds per frame (slower animation)
        self.next_frame_time = 0
        self.pending_damage = []

        # Add collision mask
        self.mask = pygame.mask.from_surface(self.image)

    def explode(self, enemies):
        """
        Create an explosion that damages enemies within radius.

        @param enemies: Group of enemy sprites to check for damage
        @return: Number of enemies killed by this explosion
        """
        if self.has_exploded:
            return 0

        # Store explosion position and start animation
        self.explosion_pos = self.rect.center
        self.has_exploded = True
        kills_count = 0

        # Play explosion sound
        explosion_sound = pygame.mixer.Sound(constant.EXPLOSION_SOUND)
        explosion_sound.play()

        # Setup animation timing
        self.frame_index = 0
        self.next_frame_time = pygame.time.get_ticks() + self.frame_duration

        # Set initial frame
        self.image = self.frames[0]
        self.rect = self.image.get_frect(center=self.explosion_pos)

        # Store enemies to damage after animation
        center = pygame.Vector2(self.rect.center)

        for enemy in enemies:
            enemy_center = pygame.Vector2(enemy.rect.center)
            distance = (enemy_center - center).length()

            if distance <= self.explosion_radius:
                # Calculate damage based on distance (more damage closer to explosion)
                damage_factor = 1 - (distance / self.explosion_radius)
                actual_damage = self.damage * damage_factor

                # Apply damage and check if enemy died
                if not enemy.is_dying and enemy.take_damage(actual_damage):
                    kills_count += 1

        return kills_count

    def update(self, dt, enemies=None):
        """
        Update explosive bullet with explosion handling.

        @param dt: Delta time for frame-rate independent movement
        @param enemies: Group of enemy sprites to check for damage
        """

        if self.has_exploded:
            # Handle animation
            current_time = pygame.time.get_ticks()
            if current_time >= self.next_frame_time:
                self.frame_index += 1
                if self.frame_index >= self.total_frames:
                    self.kill()
                    return

                self.image = self.frames[self.frame_index]
                self.next_frame_time = current_time + self.frame_duration
        else:
            # Move using the direction vector
            self.rect.center += self.direction * self.speed * dt

            # Check if lifetime expired
            if pygame.time.get_ticks() - self.spawn_time >= self.lifetime:
                if enemies:
                    self.explode(enemies)
                else:
                    # If no enemies provided, just start animation without damage
                    self.has_exploded = True
                    self.explosion_pos = self.rect.center
                    self.frame_index = 0
                    self.next_frame_time = pygame.time.get_ticks() + self.frame_duration
                    self.image = self.frames[0]
                    self.rect = self.image.get_frect(center=self.explosion_pos)

                    # Play explosion sound
                    explosion_sound = pygame.mixer.Sound(constant.EXPLOSION_SOUND)
                    explosion_sound.play()

        # # Move using the direction vector
        # self.rect.center += self.direction * self.speed * dt

        # # Check if lifetime expired
        # if pygame.time.get_ticks() - self.spawn_time >= self.lifetime:
        #     if enemies:
        #         self.explode(enemies)
        #     else:
        #         self.kill()


class Gun(pygame.sprite.Sprite):
    """
    Gun weapon that follows the player and rotates toward the mouse.

    Visual representation of the player's current weapon.
    """

    def __init__(self, player, groups, weapon_path=None, scale=1.0):
        """
        Initialize the gun sprite.

        @param player: Player object that will use this gun
        @param groups: Sprite groups to add this gun to
        @param weapon_path: Path to the weapon image
        @param scale: Scale factor for the weapon size
        """
        self.player = player
        self.distance = config.GUN_DISTANCE
        self.player_direction = pygame.Vector2(0, 1)
        self.scale = scale

        super().__init__(groups)

        # Load weapon image
        if weapon_path:
            original_img = pygame.image.load(
                join(weapon_path, "weapon.png")
            ).convert_alpha()

            orig_width, orig_height = original_img.get_size()
            new_width = int(orig_width * scale)
            new_height = int(orig_height * scale)
            self.gun_surf = pygame.transform.scale(
                original_img, (new_width, new_height)
            )
        else:
            self.gun_surf = pygame.image.load(constant.GUN_IMAGE).convert_alpha()

        self.image = self.gun_surf
        self.rect = self.image.get_frect(
            center=self.player.rect.center + self.player_direction * self.distance
        )

    def get_direction(self):
        """
        Get the direction from player to mouse cursor.
        """
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        player_pos = pygame.Vector2(config.WINDOW_WIDTH / 2, config.WINDOW_HEIGHT / 2)

        # Calculate direction vector to mouse cursor
        direction = mouse_pos - player_pos
        if direction.length() > 0:
            self.player_direction = direction.normalize()
        else:
            # Default direction if mouse is exactly at player position
            self.player_direction = pygame.Vector2(0, 1)

    def rotate_gun(self):
        """
        Rotate the gun image to point toward the mouse.
        """
        angle = degrees(atan2(self.player_direction.x, self.player_direction.y)) - 90

        # Handle flipping for different directions
        if self.player_direction.x > 0:
            self.image = pygame.transform.rotozoom(self.gun_surf, angle, 1)
        else:
            self.image = pygame.transform.rotozoom(self.gun_surf, abs(angle), 1)
            self.image = pygame.transform.flip(self.image, False, True)

    def update(self, _):
        """
        Update gun position and rotation.

        @param _: Delta time (unused in this method)
        """
        self.get_direction()
        self.rotate_gun()
        self.rect.center = (
            self.player.rect.center + self.player_direction * self.distance
        )


class Revolver(Weapon):
    """
    Revolver weapon implementation - high damage, moderate fire rate.
    """

    def __init__(self, player, groups):
        """
        Initialize the revolver.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        """
        super().__init__(player, groups)

        self.scale = config.REVOLVER_SCALE
        self.create_gun(constant.REVOLVER_PATH)
        self.cooldown = config.REVOLVER_COOLDOWN
        self.bullet_surf = pygame.image.load(
            join(constant.REVOLVER_PATH, "bullet.png")
        ).convert_alpha()
        self.bullet_speed = config.REVOLVER_BULLET_SPEED
        self.bullet_lifetime = config.REVOLVER_BULLET_LIFETIME
        self.bullet_damage = config.REVOLVER_DAMAGE
        self.weapon_type = constant.WEAPON_TYPE_SINGLE
        self.name = constant.WEAPON_REVOLVER

    def shoot(self):
        """
        Create a bullet and play shooting sound.
        """
        if self.can_shoot:
            self.shoot_sound.play()
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bullet(
                self.bullet_surf,
                pos,
                self.gun.player_direction,
                (self.all_sprites, self.bullet_sprites),
                self.bullet_speed,
                self.bullet_lifetime,
                self.bullet_damage,
            )
            self.create_muzzle_flash(pos, self.gun.player_direction)
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()


class M1911(Weapon):
    """
    M1911 pistol implementation - balanced, faster fire rate.
    """

    def __init__(self, player, groups):
        """
        Initialize the M1911 pistol.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        """
        super().__init__(player, groups)

        self.scale = config.M1911_SCALE
        self.create_gun(constant.M1911_PATH)
        self.cooldown = config.M1911_COOLDOWN
        self.bullet_surf = pygame.image.load(
            join(constant.M1911_PATH, "bullet.png")
        ).convert_alpha()
        self.bullet_speed = config.M1911_BULLET_SPEED
        self.bullet_lifetime = config.M1911_BULLET_LIFETIME
        self.bullet_damage = config.M1911_DAMAGE
        self.weapon_type = constant.WEAPON_TYPE_SINGLE
        self.name = constant.WEAPON_M1911

    def shoot(self):
        """
        Create a bullet and play shooting sound.
        """
        if self.can_shoot:
            self.shoot_sound.play()
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bullet(
                self.bullet_surf,
                pos,
                self.gun.player_direction,
                (self.all_sprites, self.bullet_sprites),
                self.bullet_speed,
                self.bullet_lifetime,
                self.bullet_damage,
            )
            self.create_muzzle_flash(pos, self.gun.player_direction)
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()


class SCARL(Weapon):
    """
    SCAR-L rifle implementation - rapid fire with moderate damage.
    """

    def __init__(self, player, groups):
        """
        Initialize the SCAR-L rifle.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        """
        super().__init__(player, groups)

        self.scale = config.SCARL_SCALE
        self.create_gun(constant.SCARL_PATH)
        self.cooldown = config.SCARL_COOLDOWN
        self.bullet_surf = pygame.image.load(
            join(constant.SCARL_PATH, "bullet.png")
        ).convert_alpha()
        self.bullet_speed = config.SCARL_BULLET_SPEED
        self.bullet_lifetime = config.SCARL_BULLET_LIFETIME
        self.bullet_damage = config.SCARL_DAMAGE
        self.weapon_type = constant.WEAPON_TYPE_SINGLE
        self.name = constant.WEAPON_SCARL

    def shoot(self):
        """
        Create a bullet and play shooting sound.
        """
        if self.can_shoot:
            self.shoot_sound.play()
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bullet(
                self.bullet_surf,
                pos,
                self.gun.player_direction,
                (self.all_sprites, self.bullet_sprites),
                self.bullet_speed,
                self.bullet_lifetime,
                self.bullet_damage,
            )
            self.create_muzzle_flash(pos, self.gun.player_direction)
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()


class AK47(Weapon):
    """
    AK-47 rifle implementation - high damage with decent fire rate.
    """

    def __init__(self, player, groups):
        """
        Initialize the AK-47 rifle.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        """
        super().__init__(player, groups)

        self.scale = config.AK47_SCALE
        self.create_gun(constant.AK47_PATH)
        self.cooldown = config.AK47_COOLDOWN
        self.bullet_surf = pygame.image.load(
            join(constant.AK47_PATH, "bullet.png")
        ).convert_alpha()
        self.bullet_speed = config.AK47_BULLET_SPEED
        self.bullet_lifetime = config.AK47_BULLET_LIFETIME
        self.bullet_damage = config.AK47_DAMAGE
        self.weapon_type = constant.WEAPON_TYPE_SINGLE
        self.name = constant.WEAPON_AK47

    def shoot(self):
        """
        Create a bullet and play shooting sound.
        """
        if self.can_shoot:
            self.shoot_sound.play()
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bullet(
                self.bullet_surf,
                pos,
                self.gun.player_direction,
                (self.all_sprites, self.bullet_sprites),
                self.bullet_speed,
                self.bullet_lifetime,
                self.bullet_damage,
            )
            self.create_muzzle_flash(pos, self.gun.player_direction)
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()


class RemingtonM10(Weapon):
    """
    Remington M10 shotgun - shoots multiple pellets in a spread pattern.
    """

    def __init__(self, player, groups):
        """
        Initialize the Remington M10 shotgun.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        """
        super().__init__(player, groups)

        self.scale = config.REMINGTON_SCALE
        self.create_gun(constant.REMINGTON_PATH)
        self.cooldown = config.REMINGTON_COOLDOWN
        self.bullet_surf = pygame.image.load(
            join(constant.REMINGTON_PATH, "bullet.png")
        ).convert_alpha()
        self.bullet_speed = config.REMINGTON_BULLET_SPEED
        self.bullet_lifetime = config.REMINGTON_BULLET_LIFETIME
        self.bullet_damage = config.REMINGTON_DAMAGE
        self.spread = config.REMINGTON_SPREAD
        self.pellet_count = config.REMINGTON_PELLET_COUNT
        self.weapon_type = constant.WEAPON_TYPE_SHOTGUN
        self.name = constant.WEAPON_REMINGTON

    def shoot(self):
        """
        Create multiple bullets in a spread pattern and play shooting sound.
        """
        if self.can_shoot:
            self.shoot_sound.play()
            pos = self.gun.rect.center + self.gun.player_direction * 50
            base_direction = self.gun.player_direction
            base_angle = atan2(base_direction.y, base_direction.x)

            # Create pellets in a spread pattern
            for i in range(self.pellet_count):
                angle_offset = radians(
                    (i - (self.pellet_count - 1) / 2)
                    * (self.spread / (self.pellet_count - 1))
                )
                new_angle = base_angle + angle_offset
                pellet_direction = pygame.Vector2(
                    cos(new_angle), sin(new_angle)
                ).normalize()

                Bullet(
                    self.bullet_surf,
                    pos,
                    pellet_direction,
                    (self.all_sprites, self.bullet_sprites),
                    self.bullet_speed,
                    self.bullet_lifetime,
                    self.bullet_damage,
                )

            self.create_muzzle_flash(pos, self.gun.player_direction)
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()


class RPG(Weapon):
    """
    RPG launcher - fires explosive rockets with large blast radius.
    """

    def __init__(self, player, groups, enemy_sprites=None):
        """
        Initialize the RPG launcher.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        @param enemy_sprites: Enemy sprites group for explosion damage
        """
        super().__init__(player, groups)

        self.scale = config.RPG_SCALE
        self.create_gun(constant.RPG_PATH)
        self.cooldown = config.RPG_COOLDOWN
        self.bullet_surf = pygame.image.load(
            join(constant.RPG_PATH, "bullet.png")
        ).convert_alpha()
        self.bullet_speed = config.RPG_BULLET_SPEED
        self.bullet_lifetime = config.RPG_BULLET_LIFETIME
        self.bullet_damage = config.RPG_DAMAGE
        self.explosion_radius = config.RPG_EXPLOSION_RADIUS
        self.bullet_scale = config.RPG_BULLET_SCALE
        self.enemy_sprites = enemy_sprites
        self.weapon_type = constant.WEAPON_TYPE_EXPLOSIVE
        self.name = constant.WEAPON_RPG

    def set_enemy_sprites(self, enemy_sprites):
        """
        Set the enemy sprites group for explosion damage.

        @param enemy_sprites: Sprite group containing enemies
        """
        self.enemy_sprites = enemy_sprites

    def shoot(self):
        """
        Create an explosive rocket and play shooting sound.
        """
        if self.can_shoot:
            self.shoot_sound.play()
            # Use the same direction logic as other weapons
            direction = self.gun.player_direction
            pos = self.gun.rect.center + direction * 50

            explosion_frames = Weapon.load_explosion_frames()

            ExplosiveBullet(
                self.bullet_surf,
                pos,
                explosion_frames,
                direction,
                (self.all_sprites, self.bullet_sprites),
                self.bullet_speed,
                self.bullet_lifetime,
                self.bullet_damage,
                self.explosion_radius,
                self.bullet_scale,
            )

            self.create_muzzle_flash(pos, self.gun.player_direction)
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()


class M32GrenadeLauncher(Weapon):
    """
    M32 Grenade Launcher - fires explosive grenades with medium blast radius.
    """

    def __init__(self, player, groups, enemy_sprites=None):
        """
        Initialize the M32 Grenade Launcher.

        @param player: Player object that will use this weapon
        @param groups: Sprite groups to add this weapon to
        @param enemy_sprites: Enemy sprites group for explosion damage
        """
        super().__init__(player, groups)

        self.scale = config.M32_SCALE
        self.create_gun(constant.M32_PATH)
        self.cooldown = config.M32_COOLDOWN
        self.bullet_surf = pygame.image.load(
            join(constant.M32_PATH, "bullet.png")
        ).convert_alpha()
        self.bullet_speed = config.M32_BULLET_SPEED
        self.bullet_lifetime = config.M32_BULLET_LIFETIME
        self.bullet_damage = config.M32_DAMAGE
        self.explosion_radius = config.M32_EXPLOSION_RADIUS
        self.bullet_scale = config.M32_BULLET_SCALE
        self.enemy_sprites = enemy_sprites
        self.weapon_type = constant.WEAPON_TYPE_EXPLOSIVE
        self.name = constant.WEAPON_M32

    def set_enemy_sprites(self, enemy_sprites):
        """
        Set the enemy sprites group for explosion damage.

        @param enemy_sprites: Sprite group containing enemies
        """
        self.enemy_sprites = enemy_sprites

    def shoot(self):
        """
        Create an explosive grenade and play shooting sound.
        """
        if self.can_shoot:
            self.shoot_sound.play()
            # Use the same direction logic as other weapons
            direction = self.gun.player_direction
            pos = self.gun.rect.center + direction * 50

            explosion_frames = Weapon.load_explosion_frames()

            ExplosiveBullet(
                self.bullet_surf,
                pos,
                explosion_frames,
                direction,
                (self.all_sprites, self.bullet_sprites),
                self.bullet_speed,
                self.bullet_lifetime,
                self.bullet_damage,
                self.explosion_radius,
                self.bullet_scale,
            )

            self.create_muzzle_flash(pos, self.gun.player_direction)
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()


class WeaponManager:
    """
    Manages weapon switching and access to current weapon.

    Handles creating, switching, and keeping track of all weapons.
    """

    def __init__(self, player, groups, enemy_sprites=None):
        """
        Initialize the weapon manager.

        @param player: Player object that will use the weapons
        @param groups: Sprite groups to add weapons to
        @param enemy_sprites: Enemy sprites for explosive weapons
        """
        self.player = player
        self.groups = groups
        self.enemy_sprites = enemy_sprites

        # Define available weapon classes
        self.weapon_classes = {
            1: Revolver,
            2: M1911,
            3: SCARL,
            4: AK47,
            5: RemingtonM10,
            6: RPG,
            7: M32GrenadeLauncher,
        }

        # Initialize weapons dictionary and current weapon
        self.weapons = {}
        self.current_weapon_index = 1
        self.current_weapon = None
        self.switch_weapon(self.current_weapon_index)

    def switch_weapon(self, index):
        """
        Switch to a different weapon.

        @param index: Index of the weapon to switch to (1-7)
        @return: True if switch was successful, False otherwise
        """
        if index not in self.weapon_classes:
            return False

        # If already using this weapon, do nothing
        if index == self.current_weapon_index and self.current_weapon:
            return True

        # Remove current weapon's gun sprite
        if self.current_weapon and hasattr(self.current_weapon, "remove_gun"):
            self.current_weapon.remove_gun()

        # Create new weapon if it doesn't exist
        if index not in self.weapons:
            weapon_class = self.weapon_classes[index]
            self.weapons[index] = weapon_class(self.player, self.groups)

            # Set enemy sprites for explosive weapons
            if self.enemy_sprites and hasattr(self.weapons[index], "set_enemy_sprites"):
                self.weapons[index].set_enemy_sprites(self.enemy_sprites)
        else:
            # Recreate gun for existing weapon if needed
            weapon = self.weapons[index]
            if not weapon.gun:
                weapon_paths = {
                    constant.WEAPON_REVOLVER: constant.REVOLVER_PATH,
                    constant.WEAPON_M1911: constant.M1911_PATH,
                    constant.WEAPON_SCARL: constant.SCARL_PATH,
                    constant.WEAPON_AK47: constant.AK47_PATH,
                    constant.WEAPON_REMINGTON: constant.REMINGTON_PATH,
                    constant.WEAPON_RPG: constant.RPG_PATH,
                    constant.WEAPON_M32: constant.M32_PATH,
                }
                weapon.create_gun(weapon_paths[weapon.name])

        # Update current weapon references
        self.current_weapon_index = index
        self.current_weapon = self.weapons[index]
        return True

    def handle_input(self, event):
        """
        Handle keyboard input for weapon switching.

        @param event: Pygame event to process
        @return: True if a weapon switch occurred, False otherwise
        """
        if event.type == pygame.KEYDOWN:
            if event.key in [
                pygame.K_1,
                pygame.K_2,
                pygame.K_3,
                pygame.K_4,
                pygame.K_5,
                pygame.K_6,
                pygame.K_7,
            ]:
                index = event.key - pygame.K_0
                return self.switch_weapon(index)
        return False

    def gun_timer(self):
        """
        Update the current weapon's cooldown timer.
        """
        if self.current_weapon:
            self.current_weapon.gun_timer()

    def shoot(self):
        """
        Fire the current weapon if player is alive.
        """
        # Only shoot if player is alive and not dying
        if self.current_weapon and not self.player.is_dying:
            self.current_weapon.shoot()

    def set_enemy_sprites(self, enemy_sprites):
        """
        Update the enemy sprites reference for all weapons.

        @param enemy_sprites: New enemy sprites group
        """
        self.enemy_sprites = enemy_sprites
        for weapon in self.weapons.values():
            if hasattr(weapon, "set_enemy_sprites"):
                weapon.set_enemy_sprites(enemy_sprites)

    def update_bullet_collisions(self, collision_sprites=None):
        """
        Update explosive bullets to check for collisions.

        @param collision_sprites: Sprites to check for collision against
        """
        for sprite in self.groups[1]:
            if isinstance(sprite, ExplosiveBullet):
                for collision in collision_sprites:
                    if sprite.rect.colliderect(collision.rect):
                        sprite.explode(self.enemy_sprites)
                        break

    def remove_all_weapons(self):
        """
        Remove all visible weapon sprites when player dies.
        """
        if self.current_weapon and hasattr(self.current_weapon, "remove_gun"):
            self.current_weapon.remove_gun()
