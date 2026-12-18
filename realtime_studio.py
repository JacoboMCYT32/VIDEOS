"""AI Film Studio — adaptador original WebGL para motor privado taller-3d (ZIP).
No distribuye el taller ni abre puertos. CPU explícita, sin API de pago."""
import argparse,base64,hashlib,io,json,mimetypes,os,shutil,subprocess,time,zipfile
from pathlib import Path,PurePosixPath
from PIL import Image,ImageStat
from filmstudio import prepared,qa
from studio import atomic_json
from captioning import write_captions
from audio_pipeline import mux

SOURCE=Path(__file__).resolve().parent/'engines/realtime/watermill.js'
ORIGIN='http://afs-realtime.local'
PREFIX='taller-3d/.agents/skills/motion-3d/motor/'
SUPPORTED={'watermill','mill_room'}

def verify_project(data):
    for shot in data['shots']:
        if shot['scene'] not in SUPPORTED:raise ValueError('El backend WebGL inicial admite watermill y mill_room.')
    v=data['video']
    if (v['width'],v['height']) not in ((360,640),(540,960),(1080,1920)):raise ValueError('Perfil vertical no admitido')

def allowed_archive_path(name):
    return (name.startswith(PREFIX) and
            name[len(PREFIX):].split('/')[0] in ('pagina','three','fuentes') and
            '\\' not in name and '..' not in PurePosixPath(name).parts and
            not name.endswith('/') and PurePosixPath(name).suffix in ('.js','.mjs','.html','.ttf','.txt','.woff','.woff2',''))

class Engine:
    def __init__(self,archive):
        self.archive=Path(archive).resolve()
        if not self.archive.is_file():raise FileNotFoundError('Falta taller-3d.zip privado en Drive')
        self.zip=zipfile.ZipFile(self.archive)
        self.members={}
        for i in self.zip.infolist():
            if allowed_archive_path(i.filename):
                if i.file_size>24*1024*1024:raise ValueError('Recurso del motor demasiado grande')
                name='/'+i.filename[len(PREFIX):]
                if name in self.members:raise ValueError('Recurso duplicado en ZIP')
                self.members[name]=i
        if not all(x in self.members for x in ['/pagina/index.html','/pagina/motor.js','/three/three.module.min.js']):
            raise ValueError('ZIP no corresponde a taller-3d (ruta motor/pagina y three requerida)')
        if sum(i.file_size for i in self.members.values())>128*1024*1024:raise ValueError('Motor demasiado grande')
        sig=hashlib.sha256()
        for name,i in sorted(self.members.items()):
            sig.update(name.encode());sig.update(self.zip.read(i))
        self.digest=sig.hexdigest()
    def close(self):self.zip.close()
    def handler(self,config):
        from urllib.parse import urlsplit,unquote
        source=SOURCE.read_bytes()
        def route_handler(route):
            u=urlsplit(route.request.url)
            if (u.scheme,u.netloc)!=('http','afs-realtime.local'):
                route.abort();return
            p=unquote(u.path)
            if '..' in PurePosixPath(p).parts or '\\' in p:
                route.abort();return
            if p=='/':p='/pagina/index.html'
            if p=='/escena/scene.js':body=source
            elif p=='/escena/config.js':body=('export const shot='+json.dumps(config,ensure_ascii=True)+';').encode()
            elif p in self.members:body=self.zip.read(self.members[p])
            else:route.fulfill(status=404,body='No encontrado');return
            mime='text/javascript' if p.endswith(('.js','.mjs')) else (mimetypes.guess_type(p)[0] or 'application/octet-stream')
            route.fulfill(status=200,body=body,content_type=mime)
        return route_handler

def valid_image(path,width,height):
    try:
        with Image.open(path) as im:
            if im.format!='JPEG' or im.size!=(width,height):return False
            im.load()
            return ImageStat.Stat(im.convert('L').resize((32,32))).stddev[0]>2
    except (OSError,ValueError):return False

def frame_eta(shots):
    remaining=sum(j['selected_frames']-j['completed'] for j in shots)
    if not remaining:return 0.0
    count=sum(j['rendered'] for j in shots)
    seconds=sum(j.get('capture_seconds',0) for j in shots)
    return round(seconds/count*remaining,1) if count and seconds>0 else None

def browser_options(chromium):
    exe=chromium
    opts=dict(headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--force-device-scale-factor=1','--disable-background-timer-throttling'])
    if exe:opts['executable_path']=exe
    return opts

def run(work,archive,*,probe=None,shot_id=None,chromium=None,quality='final',approve=False):
    if probe is None and not approve:raise ValueError('Render completo requiere --approve')
    if probe is not None and not 1<=probe<=24:raise ValueError('Sonda: entre 1 y 24 frames')
    if quality not in ('boceto','final'):raise ValueError('Calidad WebGL no admitida')
    if shot_id and probe is None:raise ValueError('La selección de plano solo aplica a probe')
    work,state,project,data=prepared(work);verify_project(data)
    v=data['video'];w,h,fps=v['width'],v['height'],v['fps']
    engine=Engine(archive);dest=work/'realtime';dest.mkdir(exist_ok=True)
    started=time.monotonic();jobs=[];timeline=0
    # Diferencias de resolución/calidad/escena/tiempo/archivo crean caché independiente.
    from importlib.metadata import version as package_version, PackageNotFoundError
    try:browser_package=package_version('playwright')
    except PackageNotFoundError:browser_package='not installed'
    version=hashlib.sha256(Path(__file__).read_bytes()+SOURCE.read_bytes()).hexdigest()
    status={'engine':'three-webgl','device_requested':'CPU software','quality':quality,'state':'checking_cache','resolution':[w,h],'fps':fps,'shots':[]}
    status_file=dest/('probe_status.json' if probe else 'status.json')
    def report():
        total=sum(j['selected_frames'] for j in status['shots']);done=sum(j['completed'] for j in status['shots'])
        fresh=sum(j['rendered'] for j in status['shots']);elapsed=time.monotonic()-started
        status['progress']={'completed':done,'total':total,'new_frames':fresh,'cached_frames':sum(j['cached'] for j in status['shots']),
                            'elapsed_seconds':round(elapsed,2),'eta_seconds':frame_eta(status['shots'])}
        atomic_json(status_file,status)
        print(f'AFS_WEBGL {done}/{total} | {elapsed:.1f}s | ETA: {status["progress"]["eta_seconds"]}',flush=True)
    try:
        for shot in data['shots']:
            n=round(shot['duration']*fps);config=dict(shot,start_frame=timeline,fps=fps);timeline+=n
            if shot_id and shot['id']!=shot_id:continue
            frames=list(range(1,min(probe,n)+1)) if probe else list(range(1,n+1))
            visual={k:v for k,v in config.items() if k not in ('caption','caption_end_frame')}
            key=hashlib.sha256(json.dumps([visual,v,quality,engine.digest,version,'swiftshader',browser_package,chromium],sort_keys=True).encode()).hexdigest()[:16]
            directory=dest/shot['id']/key;directory.mkdir(parents=True,exist_ok=True)
            missing=[f for f in frames if not valid_image(directory/f'frame_{f:06d}.jpg',w,h)]
            cached=len(frames)-len(missing)
            item={'id':shot['id'],'total_frames':n,'selected_frames':len(frames),'completed':cached,'cached':cached,'rendered':0,'folder':str(directory),'state':'pending'}
            status['shots'].append(item);jobs.append((config,frames,missing,item,directory))
        if not jobs:raise ValueError('Plano desconocido')
        status['state']='rendering';report()
        if any(j[2] for j in jobs):
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                launch_started=time.monotonic()
                browser=p.chromium.launch(**browser_options(chromium))
                status['browser_launch_seconds']=round(time.monotonic()-launch_started,3)
                try:
                    for config,frames,missing,item,directory in jobs:
                        if not missing:item['state']='cached';continue
                        item['state']='rendering';item_started=time.monotonic()
                        page=browser.new_page(viewport={'width':w,'height':h})
                        errors=[]
                        page.on('pageerror',lambda e:errors.append(str(e)))
                        page.route('**/*',engine.handler(config))
                        try:
                            page.goto(ORIGIN+'/');page.wait_for_function('window.motorListo === true',timeout=90000)
                            info=page.evaluate('(d)=>cargar(d)',{'escena':'/escena/scene.js','ancho':w,'alto':h,'formato':'9:16','duracion':config['duration'],'fps':fps,'gpu':False,'calidad':quality})
                            if (info['ancho'],info['alto'])!=(w,h):raise RuntimeError('Resolución real incorrecta')
                            item['renderer']=info['webgl'];item['engine_quality']=info['calidad']
                            atomic_json(directory/'renderer.json',{'renderer':item['renderer'],'engine_quality':item['engine_quality']})
                            if errors:raise RuntimeError('Error de navegador: '+errors[0])
                            item['setup_seconds']=round(time.monotonic()-item_started,3)
                            capture_started=time.monotonic()
                            for f in missing:
                                jpg=base64.b64decode(page.evaluate('t=>captura(t,0.95)',(f-1)/fps),validate=True)
                                target=directory/f'frame_{f:06d}.jpg';tmp=target.with_suffix('.partial.jpg');tmp.write_bytes(jpg)
                                if not valid_image(tmp,w,h):tmp.unlink(missing_ok=True);raise RuntimeError('Captura inválida o vacía')
                                if errors:raise RuntimeError('Error de navegador: '+errors[0])
                                tmp.replace(target);item['completed']+=1;item['rendered']+=1
                                item['capture_seconds']=time.monotonic()-capture_started
                                report()
                            item['capture_seconds']=round(time.monotonic()-capture_started,3)
                            item['seconds_per_new_frame']=round(item['capture_seconds']/item['rendered'],3)
                            item['wall_seconds']=round(time.monotonic()-item_started,2);item['state']='done'
                        finally:page.close()
                finally:browser.close()
        for _,_,_,item,directory in jobs:
            if item['state']=='pending':item['state']='cached'
            meta=directory/'renderer.json'
            if meta.is_file():
                try:
                    metadata=json.loads(meta.read_text())
                    if not isinstance(metadata,dict):raise ValueError('Metadatos inválidos')
                    for field in ('renderer','engine_quality'):
                        if field in metadata:item[field]=metadata[field]
                except (OSError,ValueError):
                    item['metadata_warning']='renderer.json ilegible; imágenes verificadas conservadas'
        if probe:
            status['state']='probe_ready';report();return status
        status['state']='assembling';report()
        delivery=dest/'delivery';delivery.mkdir(exist_ok=True)
        captions=write_captions(data,delivery)
        target=delivery/'visual.mp4';tmp=delivery/'visual.partial.mp4'
        command=['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','-']
        if captions:command+=['-vf','ass=captions.ass']
        command+=['-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',tmp.name]
        with subprocess.Popen(command,cwd=delivery,stdin=subprocess.PIPE) as ff:
            try:
                for config,frames,_,item,directory in jobs:
                    for f in frames:ff.stdin.write((directory/f'frame_{f:06d}.jpg').read_bytes())
                ff.stdin.close()
                if ff.wait():raise RuntimeError('FFmpeg falló')
            except BaseException:
                if ff.poll() is None:ff.kill()
                raise
        tmp.replace(target);video=delivery/'video.mp4';mux(target,state['audio']['track'],video,None,None)
        result=qa(video,data);result.update(video=str(video),engine='three-webgl',artistic_review='required',quality_warnings=['WebGL CPU usa escala interna reducida: 0.67 final / 0.5 boceto; resolución del archivo no prueba nitidez nativa.'])
        atomic_json(delivery/'qa.json',result)
        if not result['technical_pass']:raise RuntimeError('QA técnica falló')
        status['state']='done';status['video']=str(video);report();return status
    except BaseException as e:
        status['state']='interrupted' if isinstance(e,KeyboardInterrupt) else 'error';status['error']=str(e)
        report();raise
    finally:engine.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['probe','render'])
    p.add_argument('--work',required=True);p.add_argument('--archive',required=True)
    p.add_argument('--shot');p.add_argument('--frames',type=int,default=6);p.add_argument('--chromium');p.add_argument('--quality',choices=['boceto','final'],default='final');p.add_argument('--approve',action='store_true')
    a=p.parse_args()
    r=run(a.work,a.archive,probe=a.frames if a.command=='probe' else None,shot_id=a.shot,chromium=a.chromium,quality=a.quality,approve=a.approve)
    print(json.dumps(r,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
