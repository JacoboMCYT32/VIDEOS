import json
import unittest
from pathlib import Path
from asset_catalog import load_catalog, require_asset, validate_script

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.index = load_catalog()
    def test_existing_mill(self):
        path = Path(__file__).resolve().parents[1] / "projects/v3_watermill/script.json"
        validate_script(json.loads(path.read_text(encoding="utf-8")), self.index)
    def test_unknown_scene(self):
        with self.assertRaisesRegex(ValueError, "Unknown scene"):
            require_asset(self.index, "scene", "missing")
    def test_planned_scene(self):
        with self.assertRaisesRegex(ValueError, "not implemented"):
            require_asset(self.index, "scene", "lighthouse_coast")
    def test_unknown_actor(self):
        with self.assertRaisesRegex(ValueError, "Unknown actor"):
            validate_script({"shots":[{"scene":"watermill","action":"walk","actors":["missing"]}]}, self.index)
