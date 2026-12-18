import unittest
from subtitle_ass import render_ass
from audio_effects import place_effects

class DeliveryTests(unittest.TestCase):
    def test_ass(self):
        self.assertIn("0:00:01.25,0:00:02.50",render_ass([{"start":1.25,"end":2.5,"text":"Elías"}]))
    def test_control(self):
        with self.assertRaises(ValueError):
            render_ass([{"start":0,"end":1,"text":"{bad}"}])
    def test_effect(self):
        self.assertEqual(place_effects(4,2,[{"start":.5,"asset":"water","gain":.5}],{"water":{"rate":2,"samples":[1,1]}}),[0,.5,.5,0])
    def test_overrun(self):
        with self.assertRaises(ValueError):
            place_effects(1,2,[{"start":1,"asset":"water"}],{"water":{"rate":2,"samples":[1]}})
