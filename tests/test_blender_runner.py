import copy
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from blender_runner import load, frame_valid


class BlenderRunnerTests(unittest.TestCase):
    def test_manifest(self):
        d=load("projects/blender_demo/project.json")
        self.assertEqual(d["engine"],"blender")
        self.assertEqual(len(d["shots"]),1)

    def test_duplicate_shot(self):
        d=load("projects/blender_demo/project.json")
        d["shots"].append(copy.deepcopy(d["shots"][0]))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"manifest.json";p.write_text(json.dumps(d))
            with self.assertRaises(ValueError): load(p)

    def test_corrupted_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"frame.png"
            self.assertFalse(frame_valid(p,{"width":320,"height":180}))
            Image.new("RGB",(320,180)).save(p)
            self.assertTrue(frame_valid(p,{"width":320,"height":180}))
            p.write_bytes(b"PNG invalid")
            self.assertFalse(frame_valid(p,{"width":320,"height":180}))
