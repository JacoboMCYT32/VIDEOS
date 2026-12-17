import unittest
from engines.blender.v24_motion import step,WALK_SPEED,PERIOD,STANCE,blink_at,wrist
class MotionTests(unittest.TestCase):
    def test_support_foot_lock(self):
        for t in [.02,.12,.30]:
            y,z=step(t,'L');y2,z2=step(t+.01,'L')
            self.assertAlmostEqual(y2-y,WALK_SPEED*.01)
            self.assertEqual((z,z2),(0,0))
    def test_swing_and_blink(self):
        self.assertGreater(step(PERIOD*.8,'L')[1],.08)
        self.assertLess(blink_at(.72),.1)
        self.assertNotEqual(wrist('work','L',(-.34,-.09,.96),1,2),(-.34,-.09,.96))
