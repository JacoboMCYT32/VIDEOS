import tempfile
import unittest
from pathlib import Path
from render_checkpoint import atomic_json,file_digest,inspect_frames

class CheckpointTests(unittest.TestCase):
    def test_resume_corruption_and_key(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            frame=root/"0001.jpg"
            frame.write_bytes(b"sample")
            checkpoint=root/"checkpoint.json"
            atomic_json(checkpoint,{"key":"a","frames":{frame.name:file_digest(frame)}})
            self.assertEqual(inspect_frames(root,[frame.name,"0002.jpg"],checkpoint,"a")["reusable"],[frame.name])
            self.assertEqual(inspect_frames(root,[frame.name],checkpoint,"b")["missing"],[frame.name])
            frame.write_bytes(b"corrupt")
            self.assertEqual(inspect_frames(root,[frame.name],checkpoint,"a")["missing"],[frame.name])
    def test_bad_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"checkpoint.json"
            p.write_text("{")
            self.assertEqual(inspect_frames(d,["1.jpg"],p,"a")["missing"],["1.jpg"])
