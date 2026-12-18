import copy,json,tempfile,unittest
from pathlib import Path
from blender_runner import load
class QualityTests(unittest.TestCase):
    def test_schema4_and_quality(self):
        data=json.loads(Path('projects/v22_lighthouse/project.json').read_text())
        data['schema']=4
        data['shots'][0].update(look='soft',lens_mm=40,exposure=.2,samples=32)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'p.json';p.write_text(json.dumps(data));self.assertEqual(load(p)['schema'],4)
            for k,v in [('look','bogus'),('lens_mm',4),('exposure',True),('samples',300),('fstop',1)]:
                d=copy.deepcopy(data);d['shots'][0][k]=v;p.write_text(json.dumps(d))
                with self.subTest(k=k),self.assertRaises(ValueError):load(p)

    def test_actions_require_compatible_scene(self):
        data=json.loads(Path('projects/v3_watermill/project.json').read_text())
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'p.json'
            for index,action in ((0,'work'),(2,'walk')):
                changed=copy.deepcopy(data);changed['shots'][index]['action']=action
                p.write_text(json.dumps(changed))
                with self.subTest(index=index),self.assertRaises(ValueError):load(p)
            p.write_text(json.dumps(data));self.assertEqual(len(load(p)['shots']),5)
