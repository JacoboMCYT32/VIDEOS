import copy
import tempfile
import unittest
import json
from pathlib import Path
from blender_runner import load
from captioning import cues,timestamp,write_captions

class V2Tests(unittest.TestCase):
    def setUp(self):
        self.data=load("projects/v2_optics/project.json")
    def assert_invalid(self,change):
        d=copy.deepcopy(self.data);d["shots"][0].update(change)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project.json";p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):load(p)
    def test_v2_manifest(self):
        self.assertEqual(self.data["schema"],2)
        self.assertEqual(len({s["scene"] for s in self.data["shots"]}),2)
        self.assertEqual(len({s["camera"] for s in self.data["shots"]}),3)
    def test_invalid_fields(self):
        for change in ({"scene":"unknown"},{"camera":"unknown"},{"action":"unknown"},{"seed":True},{"dof":"false"},{"caption":"{\\pos(0,0)}"}):
            with self.subTest(change=change):self.assert_invalid(change)
    def test_v1_still_supported(self):
        self.assertEqual(load("projects/blender_demo/project.json")["schema"],1)
    def test_captions(self):
        entries=list(cues(self.data))
        self.assertEqual(entries[-1][1],2.25)
        self.assertEqual(timestamp(59.9996),"00:01:00,000")
        with tempfile.TemporaryDirectory() as tmp:
            srt,ass=write_captions(self.data,tmp)
            self.assertIn("00:00:01,500 --> 00:00:02,250",srt.read_text())
            self.assertIn("PlayResX: 320",ass.read_text())
    def test_frame_accurate_timing(self):
        self.data["shots"][0]["duration"]=.79
        self.assertEqual(list(cues(self.data))[0][1],.75)

    def test_review_manifest(self):
        d=load("projects/v2_optics/review.json")
        self.assertEqual(d["video"],{"width":540,"height":960,"fps":24})
        self.assertEqual([s["id"] for s in d["shots"]],[s["id"] for s in self.data["shots"]])
