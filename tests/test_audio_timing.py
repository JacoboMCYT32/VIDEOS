import tempfile
import unittest
import wave
from pathlib import Path
from audio_timing import inspect_pcm, check_sync
from subtitle_timing import render_srt

class AudioTimingTests(unittest.TestCase):
    def test_silence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"silence.wav"
            with wave.open(str(p),"wb") as w:
                w.setparams((1,2,8000,0,"NONE","not compressed"))
                w.writeframes(bytes(16000))
            result=inspect_pcm(p)
            self.assertEqual(result["duration"],1)
            self.assertEqual(result["rms"],0)
    def test_sync(self):
        self.assertTrue(check_sync(30,30.12)["passed"])
        self.assertFalse(check_sync(30,30.13)["passed"])
    def test_spanish(self):
        self.assertIn("00:00:01,250 --> 00:00:02,500\nElías explicó",render_srt([{"start":1.25,"end":2.5,"text":"Elías explicó"}]))
    def test_overlap(self):
        with self.assertRaises(ValueError):
            render_srt([{"start":0,"end":2,"text":"a"},{"start":1,"end":3,"text":"b"}])
