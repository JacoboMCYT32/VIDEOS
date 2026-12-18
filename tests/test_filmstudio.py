import copy,json,shutil,tempfile,unittest
from pathlib import Path
from filmstudio import draft,compile_script,prepare_project,deliver,qa
from test_cache import FAKE
import sys,stat
class FilmTests(unittest.TestCase):
    def test_text_to_plan(self):
        s=draft('Un río mueve una rueda.\nUn eje lleva el giro.','river','El río','watermill')
        self.assertEqual(s['shots'][1]['scene'],'watermill')
        self.assertEqual(compile_script(s,'final')['video'],{'width':1080,'height':1920,'fps':30})
        s['shots'][0]['scene']='fake'
        with self.assertRaises(ValueError):compile_script(s,'preview')
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe') and sys.platform!='win32','FFmpeg y POSIX requeridos')
    def test_delivery_with_simulated_blender(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);script=Path('projects/v3_watermill/script.json')
            data=json.loads(script.read_text());data['shots']=data['shots'][:2]
            for s in data['shots']:s['min_seconds']=2/12
            p=root/'script.json';p.write_text(json.dumps(data))
            fake=root/'blender';fake.write_text(FAKE.format(python=sys.executable));fake.chmod(fake.stat().st_mode|stat.S_IEXEC)
            state=prepare_project(p,root/'work','preview','off','es')
            self.assertEqual(state['duration_frames'],4)
            with self.assertRaises(ValueError):deliver(root/'work','CPU',str(fake))
            result=deliver(root/'work','CPU',str(fake),approve=True)
            self.assertTrue(result['technical_pass'])
            self.assertEqual(result['frames'],4)
            self.assertEqual(result['audio']['shots'][0]['voice_source'],'silence')
