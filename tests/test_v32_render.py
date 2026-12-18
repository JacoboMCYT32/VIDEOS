"""Pruebas del protocolo de render; el hijo simulado usa PNG y eventos reales."""
import json,os,shutil,stat,sys,tempfile,unittest
from pathlib import Path
import blender_runner as br
from filmstudio import compile_script

FAKE="""#!{python}
import sys,json
from pathlib import Path
from PIL import Image
a=sys.argv[1:]
if a==['--version']:
    print('Blender simulado 4.3.2');sys.exit(0)
g=lambda flag:a[a.index(flag)+1]
base=Path(__file__).parent
frames=list(map(int,g('--frames').split(',')))
with (base/'calls.log').open('a') as f:f.write(json.dumps(frames)+'\\n')
out=Path(g('--output'));v=json.loads(Path(g('--project')).read_text())['video']
for f in frames:
    if (base/'fail_once').exists() and int((base/'fail_once').read_text())==f:
        (base/'fail_once').unlink();sys.exit(17)
    Image.new('RGB',(v['width'],v['height']),(f,60,90)).save(out/f'frame_{{f:06d}}.png')
    (out/f'frame_{{f:06d}}.json').write_text(json.dumps({{'denoising':True}}))
    if (base/'denoise_fail').exists():print('Failed to denoise',flush=True)
    print(f'AFS_FRAME {{f}}',flush=True)
"""

@unittest.skipUnless(os.name!='nt' and shutil.which('ffmpeg') and shutil.which('ffprobe'),'POSIX y FFmpeg')
class RenderTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
        self.fake=self.root/'blender';self.fake.write_text(FAKE.format(python=sys.executable));self.fake.chmod(self.fake.stat().st_mode|stat.S_IEXEC)
        data=json.loads(Path('projects/v3_watermill/script.json').read_text())
        data['shots']=data['shots'][:1];data['shots'][0]['min_seconds']=15/12
        self.project=self.root/'project.json';self.project.write_text(json.dumps(compile_script(data,'preview')))
        self.dest=self.root/'renders'/'v3_watermill'/'preview'
    def run_render(self,**kwargs):
        return br.render(self.project,self.root/'renders','preview','CPU',str(self.fake),**kwargs)
    def calls(self):return [json.loads(x) for x in (self.root/'calls.log').read_text().splitlines()]
    def test_whole_shot_and_probe_reuse(self):
        probe=self.run_render(probe_frames=2)
        self.assertEqual(probe['state'],'probe_ready')
        self.assertFalse((self.dest/'film.mp4').exists())
        sample_frames=self.calls()[0];self.assertEqual(len(sample_frames),2)
        self.assertEqual(probe['progress']['completed'],2)
        result=self.run_render()
        self.assertEqual(len(self.calls()),2)
        self.assertEqual(set(self.calls()[1]),set(range(1,16))-set(sample_frames))
        self.assertEqual(result['progress']['cached_frames'],2)
        self.assertEqual(result['progress']['completed'],15)
        self.assertEqual(result['progress']['percent'],100)
        result=self.run_render()
        self.assertEqual(len(self.calls()),2)
        self.assertEqual(result['progress']['cached_frames'],15)
    def test_interruption_preserves_frames_and_updates_state(self):
        (self.root/'fail_once').write_text('5')
        with self.assertRaises(RuntimeError):self.run_render()
        status=json.loads((self.dest/'status.json').read_text())
        self.assertEqual(status['state'],'error')
        self.assertEqual(status['progress']['completed'],4)
        result=self.run_render()
        self.assertEqual(self.calls()[1],list(range(5,16)))
        self.assertEqual(result['progress']['cached_frames'],4)
        self.assertEqual(result['state'],'done')
    def test_explicit_batch_size_does_not_change_visual_cache(self):
        self.run_render(batch_size=12)
        self.assertEqual([len(x) for x in self.calls()],[12,3])
        self.run_render(batch_size=0)
        self.assertEqual(len(self.calls()),2)
    def test_silent_denoise_failure_invalidates_record(self):
        (self.root/'denoise_fail').touch()
        with self.assertRaisesRegex(RuntimeError,'Denoiser falló'):self.run_render()
        status=json.loads((self.dest/'status.json').read_text())
        folder=Path(status['shots'][0]['folder'])
        self.assertFalse((folder/'frame_000001.json').exists())
        self.assertEqual(status['progress']['completed'],0)
    def test_backend_rejected_for_cpu(self):
        with self.assertRaises(ValueError):self.run_render(gpu_backend='CUDA')
    def test_probes_do_not_overwrite_full_status(self):
        self.run_render()
        target=self.dest/'status.json';before=target.read_bytes()
        self.run_render(probe_frames=1,only_shot='m001')
        self.assertEqual(target.read_bytes(),before)
        self.assertTrue((self.dest/'probe_status.json').is_file())
