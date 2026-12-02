"""Build browser campaign data and textures from the canonical desktop game."""

import json
import math
import os
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import config
import constant
from level import LevelOne, LevelTwo, LevelThree, LevelFour, LevelFive, LevelSix

LEVEL_CLASSES = (LevelOne, LevelTwo, LevelThree, LevelFour, LevelFive, LevelSix)


def point(obj, tile_size):
    return {
        "x": float(obj.attrib["x"]) / tile_size,
        "z": float(obj.attrib["y"]) / tile_size,
    }


def rectangle(obj, tile_size):
    """Return the AABB of a Tiled rectangle, including object rotation."""
    x, z = (float(obj.attrib[key]) for key in ("x", "y"))
    w, d = (float(obj.attrib[key]) for key in ("width", "height"))
    angle = math.radians(float(obj.get("rotation", "0")))
    cos, sin = math.cos(angle), math.sin(angle)
    corners = [
        (x + u * cos - v * sin, z + u * sin + v * cos)
        for u, v in ((0, 0), (w, 0), (0, d), (w, d))
    ]
    xs, zs = zip(*corners)
    return {
        "x": min(xs) / tile_size,
        "z": min(zs) / tile_size,
        "w": (max(xs) - min(xs)) / tile_size,
        "d": (max(zs) - min(zs)) / tile_size,
    }


def ground_texture(map_path, root, media_dir):
    """The original maps are full-map atlases; verify their tile ordering."""
    reference = root.find("tileset")
    tileset_path = map_path.parent / reference.attrib["source"]
    atlas = ET.parse(tileset_path).getroot()
    tile_data = root.find('./layer[@name="Ground"]/data')
    count = int(root.attrib["width"]) * int(root.attrib["height"])
    firstgid = int(reference.attrib["firstgid"])
    tiles = [int(gid) for gid in tile_data.text.strip().split(",")]
    if (
        tile_data.get("encoding") != "csv"
        or tiles != list(range(firstgid, firstgid + count))
        or int(atlas.attrib["columns"]) != int(root.attrib["width"])
        or int(atlas.attrib["tilecount"]) != count
    ):
        raise ValueError(f"{map_path}: ground is no longer a sequential map atlas")
    source = tileset_path.parent / atlas.find("image").attrib["source"]
    filename = map_path.stem + source.suffix
    media_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, media_dir / filename)
    return f"media/{filename}"


def export_tuning():
    """Classic gameplay constants in browser tile/second units."""
    tile = config.TILE_SIZE
    weapons = []
    for prefix in ("REVOLVER", "M1911", "SCARL", "AK47", "REMINGTON", "RPG", "M32"):

        def value(suffix, default=None):
            name = f"{prefix}_{suffix}"
            return (
                getattr(config, name)
                if default is None
                else getattr(config, name, default)
            )

        weapons.append(
            {
                "cooldown": value("COOLDOWN") / 1000,
                "speed": value("BULLET_SPEED") / tile,
                "lifetime": value("BULLET_LIFETIME") / 1000,
                "damage": value("DAMAGE"),
                "pellets": value("PELLET_COUNT", 1),
                "spread": math.radians(value("SPREAD", 0)),
                "blast": value("EXPLOSION_RADIUS", 0) / tile,
            }
        )

    enemies = {}
    for kind, prefix in (
        ("BlueOrc", "BLUE_ORC"),
        ("BluePlant", "BLUE_PLANT"),
        ("GreenOrc", "GREEN_ORC"),
        ("MagmaSlime", "MAGMA_SLIME"),
        ("PurplePlant", "PURPLE_PLANT"),
        ("RedPlant", "RED_PLANT"),
        ("ToxicSlime", "TOXIC_SLIME"),
    ):
        frames = len(
            list(
                (ROOT / constant.ENEMY_IMAGE_PATH / kind / "attack/down").glob("*.png")
            )
        )
        if not frames:
            raise ValueError(f"No attack frames for {kind}")
        enemies[kind] = {
            "hp": getattr(config, f"{prefix}_MAX_HEALTH"),
            "speed": getattr(config, f"{prefix}_SPEED_MULTIPLIER")
            * config.ENEMY_SPEED
            / tile,
            "damage": getattr(config, f"{prefix}_DAMAGE_MULTIPLIER")
            * config.ENEMY_DAMAGE,
            "range": getattr(config, f"{prefix}_RANGE_MULTIPLIER")
            * (config.ENEMY_ATTACK_RANGE * config.ENEMY_SCALE_FACTOR)
            / tile,
            "frames": frames,
        }

    return {
        "weapons": weapons,
        "enemies": enemies,
        "player": {
            "hp": config.PLAYER_MAX_HEALTH,
            "shield": config.PLAYER_MAX_SHIELD,
            "speed": config.PLAYER_SPEED / tile,
            # The browser preserves the classic shield increment at a 60 Hz update rate.
            "shieldRegen": config.PLAYER_SHIELD_REGEN_RATE * 60,
            "shieldDelay": config.PLAYER_SHIELD_REGEN_DELAY / 1000,
            "invulnerability": config.PLAYER_INVULNERABLE_DURATION / 1000,
        },
        "enemy": {
            "spawnInterval": config.ENEMY_SPAWN_TIMER / 1000,
            "attackCooldown": config.ENEMY_ATTACK_COOLDOWN / 1000,
            "animationSpeed": config.ENEMY_ANIMATION_SPEED,
            "invulnerability": config.ENEMY_INVULNERABLE_DURATION / 1000,
            "deathDuration": config.ENEMY_DEATH_DURATION / 1000,
            "maxDistance": config.ENEMY_MAX_DISTANCE / tile,
            "relocateDelay": config.ENEMY_TELEPORT_DELAY / 1000,
            "relocateMin": config.ENEMY_TELEPORT_MIN_DISTANCE / tile,
            "relocateMax": config.ENEMY_TELEPORT_MAX_DISTANCE / tile,
        },
    }


def export_campaign(
    output_dir=ROOT / "web/generated", media_dir=ROOT / "web/public/media"
):
    """Export every canonical campaign level without initializing SDL."""
    levels = []
    for index, level_class in enumerate(LEVEL_CLASSES, 1):
        map_path = ROOT / getattr(constant, f"L{index}_MAP")
        root = ET.parse(map_path).getroot()
        tile_size = config.TILE_SIZE
        if (
            int(root.attrib["tilewidth"]) != tile_size
            or int(root.attrib["tileheight"]) != tile_size
        ):
            raise ValueError(f"{map_path}: inconsistent tile size")
        entities = root.findall('./objectgroup[@name="Entities"]/object')
        walls = root.findall('./objectgroup[@name="Collisions"]/object')
        # Current gameplay has no tile objects; prevent silently dropping them.
        if root.findall('./objectgroup[@name="Objects"]/object'):
            raise ValueError(f"{map_path}: unexpected tile objects")
        metadata = constant.MAP_INFO[level_class.__name__]
        limits = SimpleNamespace(enemy_limits={})
        level_class.set_enemy_limits(limits)
        levels.append(
            {
                "slug": map_path.stem,
                "name": metadata["name"],
                "width": int(root.attrib["width"]),
                "depth": int(root.attrib["height"]),
                "ground": ground_texture(map_path, root, media_dir),
                "music": metadata["bgm"],
                "dialogue": metadata["dialogue"],
                "player": point(
                    next(
                        obj
                        for obj in entities
                        if obj.get("name") == constant.PLAYER_ENTITY
                    ),
                    tile_size,
                ),
                "spawns": [
                    point(obj, tile_size)
                    for obj in entities
                    if obj.get("name") != constant.PLAYER_ENTITY
                ],
                "walls": [rectangle(obj, tile_size) for obj in walls],
                "limits": limits.enemy_limits,
            }
        )
    campaign = {"levels": levels, "ending": constant.ENDING_DIALOGUE}
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "campaign.json").write_text(json.dumps(campaign, indent=2) + "\n")
    (output_dir / "tuning.json").write_text(
        json.dumps(export_tuning(), indent=2) + "\n"
    )
    return campaign


if __name__ == "__main__":
    campaign = export_campaign()
    print(f"Exported {len(campaign['levels'])} campaign maps.")
