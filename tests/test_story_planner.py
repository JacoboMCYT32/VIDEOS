import unittest
from story_planner import plan_story

def script():
    return {"id":"demo","shots":[{"id":str(i),"scene":"watermill","action":"idle"} for i in range(3)]}

class PlannerTests(unittest.TestCase):
    def test_timeline(self):
        p=plan_story(script(), {"0":10,"1":10.01,"2":10})
        self.assertEqual(p["frames"],721)
        self.assertEqual(p["shots"][2]["start_frame"],481)
        self.assertEqual([s["beat"] for s in p["shots"]],["hook","development","ending"])
    def test_short_rejected(self):
        with self.assertRaisesRegex(ValueError,"30"):
            plan_story(script(), {"0":1,"1":1,"2":1})
    def test_missing_duration(self):
        with self.assertRaisesRegex(ValueError,"match"):
            plan_story(script(), {"0":10})
    def test_invalid_duration(self):
        with self.assertRaisesRegex(ValueError,"Invalid shot"):
            plan_story(script(), {"0":float("nan"),"1":10,"2":10})
