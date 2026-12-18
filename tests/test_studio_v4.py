import tempfile
import unittest
from pathlib import Path
from studio_v4 import preflight

class StudioTests(unittest.TestCase):
    def test_cinema(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"script.json").write_text("{}")
            report=preflight(p,p/"output","cinema",60,2,1000)
            self.assertEqual(report["frames"],1500)
            self.assertEqual(report["estimated_capture_seconds"],3000)
            self.assertFalse(report["render_approved"])
    def test_missing_script(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(preflight(d,d,"preview",30)["preflight_passed"])
    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            preflight(".",".","cinema",61)
