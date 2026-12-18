import unittest
from realtime_studio import frame_eta

class FrameEtaTests(unittest.TestCase):
    def test_no_measurement(self):
        self.assertIsNone(frame_eta([dict(selected_frames=10,completed=3,rendered=0)]))
    def test_cached_complete(self):
        self.assertEqual(frame_eta([dict(selected_frames=10,completed=10,rendered=0)]),0)
    def test_mixed_cache(self):
        self.assertEqual(frame_eta([dict(selected_frames=10,completed=6,rendered=2,capture_seconds=4)]),8)
    def test_multiple_shots(self):
        self.assertEqual(frame_eta([dict(selected_frames=5,completed=5,rendered=2,capture_seconds=4),dict(selected_frames=5,completed=1,rendered=1,capture_seconds=5)]),12)

if __name__ == '__main__':
    unittest.main()
