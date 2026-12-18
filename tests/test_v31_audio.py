import array,json,math,os,shutil,stat,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import audio_pipeline as ap
from filmstudio import prepare_project,prepared,compile_script,deliver
from test_cache import FAKE

class PathTests(unittest.TestCase):
    def test_script_rejects_untrusted_audio_paths(self):
        source=json.loads(Path('projects/v3_watermill/script.json').read_text())
        for path in ('../voice.wav','/tmp/voice.wav','C:/private/voice.wav','https://example.com/a.mp3','music/../../a.wav','voice.m3u','..\\voice.wav'):
            for key in ('voice_file','sfx_file'):
                data={'script_version':1,'id':'test','title':'test','shots':[dict(source['shots'][0],**{key:path})]}
                if key=='sfx_file':data['shots'][0].pop('sfx')
                with self.subTest(path=path,key=key),self.assertRaises(ValueError):compile_script(data,'preview')
    @unittest.skipIf(os.name=='nt','Symlinks POSIX')
    def test_symlink_cannot_escape_root(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);base=p/'audio';base.mkdir();outside=p/'secret.wav';outside.touch()
            (base/'escape.wav').symlink_to(outside)
            with self.assertRaises(ValueError):ap.asset_path(base,'escape.wav')

@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg requerido')
class AudioIntegration(unittest.TestCase):
    @staticmethod
    def fixture(root):
        data=json.loads(Path('projects/v3_watermill/script.json').read_text())
        data['shots']=data['shots'][:1];data['shots'][0]['min_seconds']=.25
        p=root/'script.json';p.write_text(json.dumps(data))
        return data,p

    def test_explicit_audio_root_and_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);assets=root/'private';assets.mkdir()
            voice=array.array('h',(round(12000*math.sin(i*.1)) for i in range(ap.RATE//2)))
            ap.write_pcm(assets/'voice.wav',voice)
            data,p=self.fixture(root);data['shots'][0]['voice_file']='voice.wav';p.write_text(json.dumps(data))
            with self.assertRaises(FileNotFoundError):prepare_project(p,root/'work','preview','off','es')
            prep=prepare_project(p,root/'work','preview','off','es',assets)
            self.assertEqual(prep['audio']['shots'][0]['voice_source'],'recorded')
            self.assertGreater(prep['duration_frames'],6)
            self.assertEqual(prepared(root/'work')[1]['state'],'prepared')
            # Una pista que perdió muestras tras una interrupción se detecta antes de render.
            track=Path(prep['audio']['track']);track.write_bytes(track.read_bytes()[:-1000])
            with self.assertRaises(ValueError):prepared(root/'work')
            prepare_project(p,root/'work','preview','off','es',assets)
            self.assertEqual(prepared(root/'work')[1]['state'],'prepared')

    @unittest.skipIf(os.name=='nt','Ejecutable de prueba POSIX')
    def test_espeak_cli_with_double(self):
        # Sustituto ejecutable que verifica el contrato del CLI y emite señal PCM.
        # No es voz sintetizada ni prueba del binario eSpeak real.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);data,p=self.fixture(root)
            fake=root/'espeak-ng'
            fake.write_text(f'#!{sys.executable}\n'+"""import sys,wave,math,struct
assert '-v' in sys.argv and sys.argv[sys.argv.index('-v')+1]=='es'
assert '--stdin' in sys.argv and 'río' in sys.stdin.read()
with wave.open(sys.argv[sys.argv.index('-w')+1],'wb') as f:
 f.setnchannels(1);f.setsampwidth(2);f.setframerate(22050)
 f.writeframes(b''.join(struct.pack('<h',int(10000*math.sin(i*.11))) for i in range(11025)))
""")
            fake.chmod(fake.stat().st_mode|stat.S_IEXEC)
            real_which=shutil.which
            with patch('audio_pipeline.shutil.which',side_effect=lambda name:str(fake) if name=='espeak-ng' else real_which(name)):
                state=prepare_project(p,root/'work','preview','espeak','es')
            self.assertEqual(state['audio']['shots'][0]['voice_source'],'espeak')
            self.assertGreater(state['audio']['shots'][0]['voice_seconds'],.45)
            self.assertTrue(any(x>.5 for x in prepared(root/'work')[3]['shots'][0]['voice_energy']))

    @unittest.skipUnless(shutil.which('espeak-ng') or shutil.which('espeak'),'eSpeak real no instalado')
    def test_real_espeak_route_when_available(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);data,p=self.fixture(root)
            state=prepare_project(p,root/'work','preview','espeak','es')
            self.assertEqual(state['audio']['shots'][0]['voice_source'],'espeak')
            self.assertGreater(state['audio']['shots'][0]['voice_seconds'],.1)
            self.assertTrue(any(x>0 for x in prepared(root/'work')[3]['shots'][0]['voice_energy']))

    def test_failed_render_records_error(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);data,p=self.fixture(root)
            prepare_project(p,root/'work','preview','off','es')
            with patch('filmstudio.render',side_effect=RuntimeError('simulated interruption')):
                with self.assertRaises(RuntimeError):deliver(root/'work','CPU','blender',approve=True)
            status=json.loads((root/'work'/'delivery'/'qa.json').read_text())
            self.assertEqual(status['state'],'error')
            self.assertFalse(status['technical_pass'])
