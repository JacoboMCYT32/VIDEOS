import unittest
from audio_mix import mix_samples

class MixTests(unittest.TestCase):
    def test_silence(self):
        self.assertEqual(mix_samples([0]*10,[0]*10,1000),[0]*10)
    def test_ducking(self):
        out=mix_samples([.5]*1000,[.4]*1000,1000)
        self.assertLess(out[-1],out[0])
    def test_peak(self):
        self.assertLessEqual(max(mix_samples([1]*100,[1]*100,1000)),.98)
    def test_alignment(self):
        with self.assertRaises(ValueError):
            mix_samples([0],[0,0],1000)
