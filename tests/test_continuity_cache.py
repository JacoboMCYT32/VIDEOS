import unittest
from continuity import continuity_warnings
from cache_dependencies import stage_keys

class ContinuityTests(unittest.TestCase):
    def test_mismatch(self):
        shots=[{"id":"a","continuity_end":{"prop":"left"}},{"id":"b","continuity_start":{"prop":"right"}}]
        self.assertEqual(continuity_warnings(shots)[0]["field"],"prop")
        shots[1]["continuity_reset"]=True
        self.assertEqual(continuity_warnings(shots),[])
    def test_caption_edit(self):
        a=stage_keys(visual=1,audio=2,captions=3,assembly=4)
        b=stage_keys(visual=1,audio=2,captions=5,assembly=4)
        self.assertEqual(a["images"],b["images"])
        self.assertEqual(a["audio"],b["audio"])
        self.assertNotEqual(a["delivery"],b["delivery"])
    def test_voice_motion(self):
        a=stage_keys(visual=1,audio=2,captions=3,assembly=4,voice_motion="a")
        b=stage_keys(visual=1,audio=2,captions=3,assembly=4,voice_motion="b")
        self.assertNotEqual(a["images"],b["images"])
