"""Cross-check browser campaign data against the classic maps and limits."""

import json
import math
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from tools.export_campaign import export_campaign, export_tuning
import config

ROOT = Path(__file__).resolve().parents[1]


class CampaignExportTests(unittest.TestCase):
    def test_campaign_matches_classic(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            campaign = export_campaign(output, output / "media")
            slugs = [
                "stranded_island",
                "overgrown_hamlet",
                "cursed_wasteland",
                "sunken_canals",
                "icy_vaults",
                "celestite_facility",
            ]
            self.assertEqual([level["slug"] for level in campaign["levels"]], slugs)
            self.assertEqual(
                [sum(level["limits"].values()) for level in campaign["levels"]],
                [15, 30, 40, 50, 60, 85],
            )
            self.assertEqual(campaign["ending"][-1], "Press SPACE to continue...")
            for level in campaign["levels"]:
                with self.subTest(level=level["slug"]):
                    map_path = ROOT / "assets/maps/maps" / (level["slug"] + ".tmx")
                    root = ET.parse(map_path).getroot()
                    self.assertEqual((level["width"], level["depth"]), (50, 50))
                    player = root.find('.//object[@name="Player"]')
                    self.assertAlmostEqual(
                        level["player"]["x"], float(player.attrib["x"]) / 64
                    )
                    self.assertAlmostEqual(
                        level["player"]["z"], float(player.attrib["y"]) / 64
                    )
                    enemies = root.findall('.//object[@name="Enemy"]')
                    self.assertEqual(len(level["spawns"]), len(enemies))
                    self.assertEqual(
                        len(level["walls"]),
                        len(root.findall('./objectgroup[@name="Collisions"]/object')),
                    )
                    self.assertTrue((ROOT / level["music"]).is_file())
                    texture = ROOT / "assets/maps/graphics" / (level["slug"] + ".png")
                    self.assertEqual(
                        (output / level["ground"]).read_bytes(), texture.read_bytes()
                    )
                    self.assertTrue(level["dialogue"])

            rotated = campaign["levels"][2]["walls"][2]
            self.assertTrue(math.isclose(rotated["w"], 3237.24 / 64))
            self.assertTrue(math.isclose(rotated["d"], 45.008 / 64))
            exported_tuning = json.loads((output / "tuning.json").read_text())
            self.assertEqual(exported_tuning, export_tuning())
            first = (output / "campaign.json").read_bytes()
            export_campaign(output, output / "media")
            self.assertEqual(first, (output / "campaign.json").read_bytes())

    def test_browser_tuning_tracks_classic_config(self):
        with (
            patch.object(config, "PLAYER_SPEED", 512),
            patch.object(config, "SCARL_DAMAGE", 17),
            patch.object(config, "RPG_EXPLOSION_RADIUS", 320),
            patch.object(config, "BLUE_ORC_SPEED_MULTIPLIER", 1.5),
            patch.object(config, "ENEMY_ATTACK_COOLDOWN", 1500),
        ):
            tuning = export_tuning()
            self.assertEqual(tuning["player"]["speed"], 512 / config.TILE_SIZE)
            self.assertEqual(tuning["weapons"][2]["damage"], 17)
            self.assertEqual(tuning["weapons"][5]["blast"], 320 / config.TILE_SIZE)
            self.assertEqual(
                tuning["enemies"]["BlueOrc"]["speed"],
                1.5 * config.ENEMY_SPEED / config.TILE_SIZE,
            )
            self.assertEqual(tuning["enemy"]["attackCooldown"], 1.5)


if __name__ == "__main__":
    unittest.main()
