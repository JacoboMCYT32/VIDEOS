import copy
import json
import tempfile
import unittest
from pathlib import Path
from blender_runner import load
from captioning import cues

class V22Tests(unittest.TestCase):
    def setUp(self):
        self.data=load('projects/v22_lighthouse/project.json')
    def invalid(self,updates):
        d=copy.deepcopy(self.data);d['shots'][0].update(updates)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'project.json';p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):load(p)
    def test_manifest(self):
        self.assertEqual(self.data['schema'],3)
        self.assertEqual(len(self.data['shots']),4)
        self.assertEqual({s['scene'] for s in self.data['shots']},{'lighthouse','lantern_room'})
        self.assertEqual({s['camera'] for s in self.data['shots']},{'sweep','mechanism','reaction'})
    def test_invalid(self):
        for change in ({'scene':'bogus'},{'camera':'macro'},{'action':'explain'},{'dof':'off'}):
            with self.subTest(change=change):self.invalid(change)
    def test_presets(self):
        final=load('projects/v22_lighthouse/final.json')
        review=load('projects/v22_lighthouse/review.json')
        self.assertEqual(final['video'],{'width':720,'height':1280,'fps':30})
        self.assertEqual(review['video'],{'width':432,'height':768,'fps':24})
        self.assertEqual(list(cues(final))[-1][1],12.0)
        self.assertEqual(load('projects/v2_optics/project.json')['schema'],2)
        self.assertEqual(load('projects/blender_demo/project.json')['schema'],1)
