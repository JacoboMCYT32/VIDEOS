import tempfile,unittest,zipfile
from pathlib import Path
from PIL import Image,ImageDraw
from realtime_studio import Engine,PREFIX,allowed_archive_path,valid_image,verify_project,run,browser_options
class RealtimeTests(unittest.TestCase):
    def archive(self,folder,extra='x'):
        z=Path(folder)/'motor.zip'
        with zipfile.ZipFile(z,'w') as f:
            for path in ['pagina/index.html','pagina/motor.js','three/three.module.min.js']:
                f.writestr(PREFIX+path,extra)
            f.writestr('taller-3d/private.txt','private')
        return z
    def test_allowlist(self):
        self.assertTrue(allowed_archive_path(PREFIX+'three/addons/test.js'))
        for path in [PREFIX+'pagina/../secret.js',PREFIX+'pagina/x.exe',PREFIX+'pagina/x\\a.js','taller-3d/private.js']:
            self.assertFalse(allowed_archive_path(path),path)
    def test_private_and_digest(self):
        with tempfile.TemporaryDirectory() as d:
            engine=Engine(self.archive(d));first=engine.digest
            self.assertEqual(len(engine.members),3);engine.close()
            engine=Engine(self.archive(d,'y'));self.assertNotEqual(engine.digest,first);engine.close()
    def test_image(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'test.jpg';im=Image.new('RGB',(64,64),'white');im.save(f)
            self.assertFalse(valid_image(f,64,64))
            ImageDraw.Draw(im).rectangle((0,0,30,63),fill='black');im.save(f)
            self.assertTrue(valid_image(f,64,64));self.assertFalse(valid_image(f,63,64))
    def test_invalid_profile_and_scene(self):
        verify_project({'video':{'width':540,'height':960},'shots':[{'scene':'mill_room'}]})
        with self.assertRaises(ValueError):verify_project({'video':{'width':540,'height':960},'shots':[{'scene':'lighthouse'}]})
        with self.assertRaises(ValueError):verify_project({'video':{'width':1,'height':1},'shots':[]})
    def test_requires_approval(self):
        with self.assertRaisesRegex(ValueError,'approve'):run('missing','missing')
        with self.assertRaisesRegex(ValueError,'24'):run('missing','missing',probe=25)
    def test_bundled_browser_default(self):
        self.assertNotIn('executable_path',browser_options(None))
        self.assertEqual(browser_options('/tmp/chrome')['executable_path'],'/tmp/chrome')
