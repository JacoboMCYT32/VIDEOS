"""AI Film Studio 3.2 — guion editable → preparación → aprobación → entrega.
No genera modelos arbitrarios ni llama APIs: usa la biblioteca original y FFmpeg.
"""
import argparse
import copy
import json
import math
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from blender_runner import load,render,BLENDER_DIR
from studio import ID,atomic_json,valid_video
from audio_pipeline import prepare as prepare_audio,mux,media_info,pcm_info,RATE,relative_audio_path

RESOLUTIONS={'preview':(360,640,12),'review':(540,960,24),'final':(1080,1920,30)}
CATALOG={
 'watermill':[('watermill','sweep','walk'),('watermill','mechanism','idle'),('mill_room','sweep','explain'),('mill_room','detail','work'),('mill_room','reaction','react')],
 'lighthouse':[('lighthouse','sweep','walk'),('lantern_room','sweep','explain'),('lantern_room','mechanism','inspect'),('lantern_room','reaction','react')],
}
VISUAL_KEYS={'id','scene','camera','action','seed','caption','look','dof','lens_mm','fstop','exposure','samples'}
SCRIPT_KEYS=VISUAL_KEYS|{'narration','voice_file','sfx','sfx_file','min_seconds'}

def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))

def draft(text,project_id,title,theme):
    """Cada línea de guion corresponde a un plano; asignación editorial, no IA."""
    paths=CATALOG[theme];shots=[]
    for i,line in enumerate(x.strip() for x in text.splitlines() if x.strip()):
        if len(line)>300:raise ValueError('Divide líneas largas (máximo 300 caracteres)')
        scene,cam,act=paths[min(i,len(paths)-1) if i<len(paths) else i%len(paths)]
        caption=line if len(line)<=120 else line[:117].rsplit(' ',1)[0]+'…'
        shots.append(dict(id=f's{i+1:03d}',scene=scene,camera=cam,action=act,seed=85,look='cinematic',
                          min_seconds=max(1.5,min(20,len(line.split())/2.4)),narration=line,caption=caption))
    if not shots:raise ValueError('Guion vacío')
    return {'script_version':1,'id':project_id,'title':title,'shots':shots}

def compile_script(script,mode):
    if script.get('script_version')!=1 or not ID.fullmatch(script.get('id','')):raise ValueError('script_version=1 e ID seguro requeridos')
    if not isinstance(script.get('title'),str) or not script['title'].strip():raise ValueError('title requerido')
    if not isinstance(script.get('shots'),list) or not 1<=len(script['shots'])<=200:raise ValueError('1 a 200 planos')
    w,h,fps=RESOLUTIONS[mode]
    manifest={'schema':4,'engine':'blender','id':script['id'],'title':script['title'],
              'video':dict(width=w,height=h,fps=fps),'shots':[]}
    for source in script['shots']:
        if not isinstance(source,dict) or set(source)-SCRIPT_KEYS:raise ValueError('Campo de guion no reconocido')
        for key in ('narration','voice_file','sfx_file'):
            if key in source and (not isinstance(source[key],str) or len(source[key])>(300 if key=='narration' else 4096)):
                raise ValueError(key+' inválido')
        for key in ('voice_file','sfx_file'):
            if source.get(key):relative_audio_path(source[key])
        if 'sfx' in source and source['sfx'] not in ('water','mechanism'):raise ValueError('sfx inválido')
        if source.get('sfx') and source.get('sfx_file'):raise ValueError('Selecciona un solo efecto por plano')
        shot={k:copy.deepcopy(v) for k,v in source.items() if k in VISUAL_KEYS}
        duration=source.get('min_seconds',2)
        if type(duration) not in (int,float) or not math.isfinite(duration) or not 2/fps<=duration<=120:raise ValueError('min_seconds inválido')
        shot['duration']=round(duration*fps)/fps
        manifest['shots'].append(shot)
    # El mismo validador que consume Blender.
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'manifest.json';atomic_json(p,manifest);load(p)
    return manifest

def prepare_project(script_path,work,mode,tts,voice_language,audio_root=None):
    script=read_json(script_path);manifest=compile_script(script,mode)
    work=Path(work).resolve();work.mkdir(parents=True,exist_ok=True)
    # Si se interrumpe una preparación, no habilitar render con un audio a medias.
    record=work/'production.json';atomic_json(record,{'state':'preparing','quality':mode})
    try:
        base=Path(audio_root).resolve() if audio_root is not None else Path(script_path).resolve().parent
        if not base.is_dir():raise ValueError('La carpeta de audio elegida no existe')
        audio=prepare_audio(manifest,script['shots'],base,work/'audio',tts,voice_language)
        project=work/'project.json';atomic_json(project,manifest);load(project)
        state={'state':'prepared','quality':mode,'project':str(project),'audio':audio,
               'duration_frames':sum(round(s['duration']*manifest['video']['fps']) for s in manifest['shots']),
               'notes':'Aprobación visual pendiente. La boca sigue amplitud aproximada; sin sincronización de fonemas.'}
        atomic_json(record,state);return state
    except Exception as exc:
        atomic_json(record,{'state':'error','quality':mode,'error':str(exc)});raise

def prepared(work):
    work=Path(work).resolve();state=read_json(work/'production.json')
    if state.get('state')!='prepared':raise ValueError('Ejecuta prepare correctamente primero')
    project=Path(state['project']).resolve();track=Path(state['audio']['track']).resolve()
    if project!=(work/'project.json').resolve() or track!=(work/'audio'/'timeline.wav').resolve():
        raise ValueError('El registro preparado no apunta a los archivos del directorio de trabajo')
    manifest=load(project)
    if not track.is_file():raise FileNotFoundError('Falta la pista preparada')
    fps=manifest['video']['fps'];frames=sum(round(s['duration']*fps) for s in manifest['shots'])
    expected=round(frames*RATE/fps)
    if (state['duration_frames']!=frames or state['audio']['samples']!=expected or pcm_info(track)!=expected
            or track.stat().st_size<expected*2+44):
        raise ValueError('Audio o manifiesto desincronizado: ejecuta prepare nuevamente')
    return work,state,project,manifest

def probe(work,device,blender,shot_id=None,frames=2,**options):
    """Muestras reutilizables del mismo perfil, sin montar ni comenzar la entrega."""
    work,state,project,data=prepared(work)
    if not 1<=frames<=3:raise ValueError('La calibración admite 1–3 fotogramas por plano')
    return render(project,work/'renders',state['quality'],device,blender,
                  probe_frames=frames,only_shot=shot_id,**options)

def sample(work,device,blender,shot_id=None,**options):
    work,state,project,data=prepared(work)
    chosen=shot_id or data['shots'][0]['id']
    result=probe(work,device,blender,chosen,1,**options)
    item=result['shots'][0];f=item['frames'][0];folder=Path(item['folder'])
    result={'image':str(folder/f'frame_{f:06d}.png'),'metadata':read_json(folder/f'frame_{f:06d}.json')}
    atomic_json(work/'sample.json',result);return result

def review(work,device,blender,**options):
    work,state,project,data=prepared(work)
    return render(project,work/'renders',state['quality'],device,blender,still_only=True,**options)

def qa(path,manifest):
    v=manifest['video'];frames=sum(round(s['duration']*v['fps']) for s in manifest['shots']);expected=frames/v['fps']
    info=media_info(path)
    video=next((s for s in info['streams'] if s['codec_type']=='video'),{})
    audio=next((s for s in info['streams'] if s['codec_type']=='audio'),{})
    audio_duration=float(audio.get('duration',0))
    actual=float(info['format'].get('duration',0))
    checks={'resolution_and_frames':valid_video(Path(path),v,frames),
            'fps':Fraction(video.get('avg_frame_rate','0/1'))==v['fps'],
            'audio_present':bool(audio),'audio_sync':abs(audio_duration-expected)<=.12,
            'container_duration':abs(actual-expected)<=.12}
    return {'technical_pass':all(checks.values()),'checks':checks,'frames':frames,
            'expected_seconds':expected,'actual_seconds':actual,'audio_seconds':audio_duration,
            'resolution':[v['width'],v['height']],'fps':v['fps'],
            'artistic_review':'required'}

def deliver(work,device,blender,music=None,music_license=None,approve=False,**options):
    if not approve:raise ValueError('Render completo requiere --approve tras revisar muestras y presupuesto')
    work,state,project,data=prepared(work)
    if music and not music_license:raise ValueError('Indica licencia/autorización de la música')
    delivery=work/'delivery';delivery.mkdir(exist_ok=True)
    atomic_json(delivery/'qa.json',{'state':'rendering','technical_pass':False})
    try:
        render(project,work/'renders',state['quality'],device,blender,burn_captions=True,**options)
        status=read_json(work/'renders'/data['id']/state['quality']/'status.json')
        source=status.get('captioned',status['final']);target=delivery/'video.mp4'
        mux(source,state['audio']['track'],target,music,music_license)
        result=qa(target,data)
        result.update(state='review_ready' if result['technical_pass'] else 'error',video=str(target),render_status=status,
                      music_license=music_license,audio=state['audio'],
                      quality_warnings=[s.get('quality_warning') for s in status['shots'] if s.get('quality_warning')])
        atomic_json(delivery/'qa.json',result)
    except KeyboardInterrupt:
        atomic_json(delivery/'qa.json',{'state':'interrupted','technical_pass':False});raise
    except Exception as exc:
        atomic_json(delivery/'qa.json',{'state':'error','technical_pass':False,'error':str(exc)})
        raise
    if not result['technical_pass']:raise RuntimeError('Entrega no supera QA técnica')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    d=sub.add_parser('draft');d.add_argument('--text',required=True);d.add_argument('--out',required=True);d.add_argument('--id',required=True);d.add_argument('--title',required=True);d.add_argument('--theme',choices=tuple(CATALOG),default='watermill')
    q=sub.add_parser('plan');q.add_argument('--script',required=True);q.add_argument('--mode',choices=tuple(RESOLUTIONS),default='preview')
    a=sub.add_parser('prepare');a.add_argument('--script',required=True);a.add_argument('--work',required=True);a.add_argument('--mode',choices=tuple(RESOLUTIONS),default='preview');a.add_argument('--tts',choices=['off','espeak'],default='off');a.add_argument('--voice-language',default='es');a.add_argument('--audio-root',help='Carpeta privada de audio autorizada; por defecto la del guion')
    for name in ('sample','probe','stills','render'):
        b=sub.add_parser(name);b.add_argument('--work',required=True);b.add_argument('--device',choices=['CPU','GPU'],default='CPU');b.add_argument('--blender',default=os.environ.get('BLENDER','blender'))
        b.add_argument('--gpu-backend',choices=['AUTO','OPTIX','CUDA','HIP','ONEAPI','METAL'],default='AUTO')
        b.add_argument('--batch-size',type=int,default=0)
        g=b.add_mutually_exclusive_group()
        g.add_argument('--persistent',dest='persistent',action='store_true',default=None)
        g.add_argument('--no-persistent',dest='persistent',action='store_false')
        if name in ('sample','probe'):b.add_argument('--shot')
        if name=='probe':b.add_argument('--frames',type=int,default=2)
        if name=='render':b.add_argument('--approve',action='store_true');b.add_argument('--music');b.add_argument('--music-license')
    a=p.parse_args()
    if a.command=='draft':
        script=draft(Path(a.text).read_text(encoding='utf-8'),a.id,a.title,a.theme);compile_script(script,'preview')
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);atomic_json(out,script);r={'script':str(out),'shots':len(script['shots'])}
    elif a.command=='plan':r=compile_script(read_json(a.script),a.mode)
    elif a.command=='prepare':r=prepare_project(a.script,a.work,a.mode,a.tts,a.voice_language,a.audio_root)
    else:
        options=dict(gpu_backend=a.gpu_backend,batch_size=a.batch_size,persistent=a.persistent)
        if a.command=='sample':r=sample(a.work,a.device,a.blender,a.shot,**options)
        elif a.command=='probe':r=probe(a.work,a.device,a.blender,a.shot,a.frames,**options)
        elif a.command=='stills':r=review(a.work,a.device,a.blender,**options)
        else:r=deliver(a.work,a.device,a.blender,a.music,a.music_license,a.approve,**options)
    print(json.dumps(r,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
