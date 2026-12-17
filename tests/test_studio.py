import copy
import json
import tempfile
import unittest
from pathlib import Path

from studio import load_project, render, frame, signature, valid_video


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.project=load_project("projects/demo/project.json")
        self.project["video"]={"width":320,"height":180,"fps":12}
        for scene in self.project["scenes"]:
            scene["duration"]=.25

    def test_frame(self):
        self.assertEqual(frame(self.project["scenes"][0],self.project["video"],0,3).size,(320,180))

    def test_manifest_rejects_duplicates(self):
        self.project["scenes"].append(copy.deepcopy(self.project["scenes"][0]))
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"project.json"
            p.write_text(json.dumps(self.project))
            with self.assertRaises(ValueError):
                load_project(p)

    def test_signature_changes(self):
        scene=self.project["scenes"][0]
        old=signature(scene,self.project["video"])
        scene["caption"]="Changed"
        self.assertNotEqual(old,signature(scene,self.project["video"]))

    def test_render_resume(self):
        with tempfile.TemporaryDirectory() as root:
            final=render(self.project,root)
            self.assertTrue(valid_video(final,self.project["video"],9))
            render(self.project,root)
            state=json.loads((final.parent/"status.json").read_text())
            self.assertEqual([s["state"] for s in state["scenes"]],["cached"]*3)
            self.project["scenes"][1]["caption"]="Nueva toma"
            render(self.project,root)
            state=json.loads((final.parent/"status.json").read_text())
            self.assertEqual([s["state"] for s in state["scenes"]],["cached","done","cached"])


if __name__ == "__main__":
    unittest.main()
