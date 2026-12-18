"""V2.6: preparación y montaje de audio local, sin API ni material de terceros."""
import array
import json
import math
import random
import shutil
import subprocess
import sys
import wave
from pathlib import Path,PureWindowsPath

RATE=48000

def run(*args):
    subprocess.run([str(x) for x in args],check=True)

def pcm(path):
    with wave.open(str(path),'rb') as f:
        if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,RATE):
            raise ValueError('PCM requerido: mono, 16 bits, 48 kHz')
        values=array.array('h');values.frombytes(f.readframes(f.getnframes()))
    if sys.byteorder!='little':values.byteswap()
    return values

def write_pcm(path,samples):
    data=array.array('h',samples)
    if sys.byteorder!='little':data.byteswap()
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(data.tobytes())

def relative_audio_path(relative):
    """Valida la sintaxis portable de una ruta de activo."""
    if not isinstance(relative,str) or not relative.strip() or any(c in relative for c in ("\\",":","\x00")):
        raise ValueError("Ruta de audio inválida: usa una ruta relativa")
    raw=Path(relative)
    if raw.is_absolute() or PureWindowsPath(relative).is_absolute() or ".." in raw.parts:
        raise ValueError("El audio debe permanecer dentro de su carpeta base")
    if raw.suffix.lower() not in {'.wav','.mp3','.m4a','.aac','.flac','.ogg','.opus'}:
        raise ValueError("Formato de audio local no admitido")
    return raw

def asset_path(base,relative):
    """Solo activos locales relativos al directorio elegido por el productor."""
    raw=relative_audio_path(relative)
    base=Path(base).resolve()
    target=(base/raw).resolve()
    if not target.is_relative_to(base):
        raise ValueError("El enlace de audio sale de la carpeta base")
    if target.suffix.lower() not in {'.wav','.mp3','.m4a','.aac','.flac','.ogg','.opus'}:
        raise ValueError("Formato de audio local no admitido")
    if not target.is_file():raise FileNotFoundError("No se encuentra el activo relativo "+relative)
    return target

def pcm_info(path):
    with wave.open(str(path),'rb') as f:
        if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,RATE):
            raise ValueError('PCM requerido: mono, 16 bits, 48 kHz')
        return f.getnframes()

def convert(source,dest):
    if not Path(source).is_file():raise FileNotFoundError(source)
    run('ffmpeg','-v','error','-y','-protocol_whitelist','file,pipe','-i',source,'-map','0:a:0','-vn','-ac',1,'-ar',RATE,'-c:a','pcm_s16le',dest)
    return pcm(dest)

def synthesize(text,dest,voice='es'):
    engine=shutil.which('espeak-ng') or shutil.which('espeak')
    if not engine:raise RuntimeError('Instala espeak-ng o aporta un archivo de voz por plano. No hay API de pago.')
    raw=dest.with_name(dest.stem+'_tts.wav')
    subprocess.run([engine,'-v',voice,'-s','155','-w',str(raw),'--stdin'],input=text,text=True,check=True)
    return convert(raw,dest)

def frame_energy(samples,count,fps):
    # Envolvente RMS normalizada por plano; movimiento de boca aproximado, no fonemas.
    values=[]
    for f in range(count):
        a=round(f*RATE/fps);b=min(len(samples),round((f+1)*RATE/fps))
        window=samples[a:b]
        values.append(math.sqrt(sum(x*x for x in window)/len(window)) if window else 0)
    peak=max(values,default=0)
    ref=max(peak*.70,300)
    return [round(min(1,v/ref),3) for v in values]

def procedural_effect(kind,n,seed):
    """Efectos originales sintéticos modestos; no grabaciones de campo."""
    rng=random.Random(seed);last=0.0;out=array.array('h')
    for i in range(n):
        t=i/RATE
        if kind=='water':
            last=.95*last+.05*rng.uniform(-1,1)
            sample=(last*.9+math.sin(t*math.tau*120)*.025)*(0.74+.25*math.sin(t*math.tau*.7))
        elif kind=='mechanism':
            phase=(t*3.2)%1
            sample=math.exp(-phase*14)*(.6*math.sin(t*math.tau*170)+.20*math.sin(t*math.tau*388))
        else:raise ValueError('Efecto no admitido')
        fade=min(1,i/(RATE*.08),max(0,(n-i-1)/(RATE*.12)))
        out.append(round(sample*fade*32767*.15))
    return out

def mix_pcm(voice,fx,n):
    # Atenuación del efecto, techo conservador para evitar saturación por suma.
    result=array.array('h')
    for i in range(n):
        v=voice[i] if i<len(voice) else 0
        e=fx[i] if i<len(fx) else 0
        result.append(max(-32767,min(32767,round(v*.80+e*.60))))
    return result

def prepare(manifest,script_shots,base,folder,tts='off',voice_language='es'):
    """Ajusta duración a voz, genera pista exacta por fotogramas y envolvente."""
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    if len(manifest['shots'])!=len(script_shots):raise ValueError('Guion y manifiesto tienen cantidades distintas de planos')
    fps=manifest['video']['fps'];all_samples=array.array('h');records=[];frame_cursor=0
    for shot,source in zip(manifest['shots'],script_shots):
        text=source.get('narration','').strip()
        voice=array.array('h');kind='silence'
        if source.get('voice_file'):
            voice=convert(asset_path(base,source['voice_file']),folder/(shot['id']+'_voice.wav'));kind='recorded'
        elif text and tts=='espeak':
            voice=synthesize(text,folder/(shot['id']+'_voice.wav'),voice_language);kind='espeak'
        if kind!='silence' and not voice:raise ValueError('La pista de voz está vacía: '+shot['id'])
        # Duraciones siempre enteras en fotogramas. Margen de cola sin cortar palabras.
        min_frames=round(shot['duration']*fps)
        voice_frames=math.ceil(len(voice)*fps/RATE)
        count=max(min_frames,voice_frames+math.ceil(.16*fps) if voice else 0)
        if count>120*fps:raise ValueError('Locución demasiado larga para '+shot['id'])
        shot['duration']=count/fps
        if voice:
            shot['voice_energy']=frame_energy(voice,count,fps)
            if shot.get('caption'):shot['caption_end_frame']=min(count,voice_frames)
        n=round((frame_cursor+count)*RATE/fps)-round(frame_cursor*RATE/fps)
        frame_cursor+=count
        fx=array.array('h')
        if source.get('sfx_file'):
            fx=convert(asset_path(base,source['sfx_file']),folder/(shot['id']+'_sfx.wav'))
        elif source.get('sfx'):
            fx=procedural_effect(source['sfx'],n,shot['seed'])
        all_samples.extend(mix_pcm(voice,fx,n))
        records.append({'shot':shot['id'],'voice_source':kind,'voice_seconds':round(len(voice)/RATE,3),
                        'frames':count,'start_frame':frame_cursor-count,'sfx':source.get('sfx','external' if source.get('sfx_file') else None),
                        'warning':'Narración no sintetizada (modo silencioso)' if text and not voice else None})
    target=folder/'timeline.wav';write_pcm(target,all_samples)
    return {'track':str(target.resolve()),'sample_rate':RATE,'samples':len(all_samples),'duration':len(all_samples)/RATE,'shots':records}

def media_info(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)],text=True))

def mux(video,track,dest,music=None,music_license=None):
    """Mezcla música opcional autorizada, sin recodificar el video."""
    if music and not music_license:raise ValueError('Documenta autorización o licencia de la música')
    if music and not Path(music).is_file():raise FileNotFoundError(music)
    duration=len(pcm(track))/RATE
    args=['ffmpeg','-v','error','-y','-i',str(video),'-i',str(track)]
    if music:
        # Música en bucle solo hasta duración exacta de la voz/planos.
        args+=['-stream_loop','-1','-i',str(music),'-filter_complex',
               f'[2:a]aresample={RATE},aformat=channel_layouts=mono,atrim=duration={duration:.6f},asetpts=PTS-STARTPTS,volume=0.14,afade=t=in:d=0.12,afade=t=out:st={max(0,duration-.45):.6f}:d=0.45[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92:level=0:latency=1[a]',
               '-map','0:v:0','-map','[a]']
    else:args+=['-map','0:v:0','-map','1:a:0']
    target=Path(dest);target.parent.mkdir(parents=True,exist_ok=True);tmp=target.with_name(target.stem+'.partial.mp4')
    run(*args,'-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','-t',f'{duration:.6f}',tmp)
    info=media_info(tmp)
    if not any(s['codec_type']=='audio' for s in info['streams']):raise RuntimeError('Falta audio')
    tmp.replace(target)
    return info
