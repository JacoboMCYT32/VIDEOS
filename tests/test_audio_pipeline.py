import array,json,math,shutil,tempfile,unittest
from pathlib import Path
from audio_pipeline import RATE,write_pcm,pcm,prepare,mux,frame_energy,media_info
from captioning import cues
from studio import valid_video
import subprocess

@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg requerido')
class AudioTests(unittest.TestCase):
    def test_sync_recorded_voice_and_mux(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            # Señal sintética para verificar audio; no equivale a voz real.
            samples=array.array('h',(round(11000*math.sin(i*math.tau*240/RATE)) for i in range(RATE//2)))
            write_pcm(root/'voice.wav',samples)
            data={'schema':4,'video':{'width':320,'height':180,'fps':12},'shots':[{'id':'s1','duration':.25,'seed':3,'caption':'Prueba'},{'id':'s2','duration':.25,'seed':3,'caption':'Fin'}]}
            sources=[{'narration':'Prueba','voice_file':'voice.wav','sfx':'water'},{}]
            audio=prepare(data,sources,root,root/'audio')
            total=sum(round(s['duration']*12) for s in data['shots'])
            self.assertEqual(audio['samples'],round(total*RATE/12))
            self.assertEqual(len(data['shots'][0]['voice_energy']),round(data['shots'][0]['duration']*12))
            self.assertAlmostEqual(list(cues(data))[0][1],.5)
            self.assertGreater(max(data['shots'][0]['voice_energy']),.8)
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=blue:s=320x180:r=12','-frames:v',str(total),'-c:v','libx264','-pix_fmt','yuv420p',str(root/'video.mp4')],check=True)
            out=root/'delivery.mp4'
            mux(root/'video.mp4',audio['track'],out)
            self.assertTrue(valid_video(out,data['video'],total))
            self.assertTrue(any(s['codec_type']=='audio' for s in media_info(out)['streams']))
            with self.assertRaises(ValueError):mux(root/'video.mp4',audio['track'],out,root/'voice.wav')
            mixed=root/'music_delivery.mp4'
            mux(root/'video.mp4',audio['track'],mixed,root/'voice.wav','Original synthetic test signal')
            self.assertTrue(valid_video(mixed,data['video'],total))
    def test_silent_energy(self): self.assertEqual(frame_energy(array.array('h'),2,12),[0,0])
