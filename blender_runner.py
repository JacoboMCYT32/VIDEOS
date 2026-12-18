"""Backend principal de AI Film Studio: Blender por fotogramas y FFmpeg."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from studio import ID, atomic_json, valid_video
from captioning import write_captions
from engines.blender.v23_quality import validate as validate_quality
from engines.blender.v24_motion import SCENE_ACTIONS

ROOT=Path(__file__).resolve().parent
BLENDER_DIR=ROOT/"engines"/"blender"


def load(path):
    data=json.loads(Path(path).read_text())
    if data.get("schema") not in (1,2,3,4) or data.get("engine")!="blender" or not ID.fullmatch(data["id"]):
        raise ValueError("Manifiesto Blender inválido")
    v=data["video"]
    for k,low,high in (("width",320,3840),("height",180,2160),("fps",12,60)):
        if type(v.get(k)) is not int or not low<=v[k]<=high: raise ValueError("video."+k)
    if v["width"]%2 or v["height"]%2: raise ValueError("Dimensiones pares requeridas")
    seen=set()
    if not data["shots"]: raise ValueError("Sin planos")
    for s in data["shots"]:
        if not ID.fullmatch(s["id"]) or s["id"] in seen: raise ValueError("ID de plano inválido")
        seen.add(s["id"])
        if type(s["duration"]) not in (int,float) or not 0<s["duration"]<=120 or round(s["duration"]*v["fps"])<2:
            raise ValueError("Duración inválida")
        if type(s["seed"]) is not int: raise ValueError("Semilla inválida")
        if data["schema"]==1:
            if s["scene"]!="mountain_station" or s["camera"]!="dolly":
                raise ValueError("Plantilla o cámara V1 no admitida")
        else:
            if data["schema"]==2 and (s.get("scene") not in ("workshop","gallery") or s.get("camera") not in ("establish","macro","orbit")):
                raise ValueError("Plantilla o cámara V2 no admitida")
            if "dof" in s and type(s["dof"]) is not bool: raise ValueError("dof debe ser booleano")
            if data["schema"]==2 and s.get("action") not in ("inspect","point","idle"):
                raise ValueError("Acción V2 no admitida")
            if data["schema"] in (3,4):
                if s.get("scene") not in (("lighthouse","lantern_room","watermill","mill_room") if data["schema"]==4 else ("lighthouse","lantern_room")) or s.get("camera") not in (("sweep","mechanism","reaction","detail") if data["schema"]==4 and s.get("scene") in ("watermill","mill_room") else ("sweep","mechanism","reaction")):
                    raise ValueError("Plantilla o cámara V2.2 no admitida")
                actions={"lighthouse":("walk","idle","nod"),"lantern_room":("explain","nod","idle")}
                if s.get("action") not in (SCENE_ACTIONS[s["scene"]] if data["schema"]==4 else actions[s["scene"]]): raise ValueError("Acción no admitida en este ambiente")
            if data["schema"]==4:
                validate_quality(s)
                if "caption_end_frame" in s and (type(s["caption_end_frame"]) is not int or not 1<=s["caption_end_frame"]<=round(s["duration"]*v["fps"])):
                    raise ValueError("caption_end_frame inválido")
                if "voice_energy" in s:
                    e=s["voice_energy"]
                    if not isinstance(e,list) or len(e)!=round(s["duration"]*v["fps"]) or any(type(x) not in (float,int) or not 0<=x<=1 for x in e):
                        raise ValueError("voice_energy debe tener un valor 0–1 por fotograma")
            if "caption" in s and (not isinstance(s["caption"],str) or len(s["caption"])>120 or not s["caption"].strip() or any(c in s["caption"] for c in ("\n","\r","{","}","\\"))):
                raise ValueError("Subtítulo V2 inválido")
    return data


def frame_valid(path,v):
    try:
        with Image.open(path) as im:
            if im.size!=(v["width"],v["height"]) or im.format!="PNG": return False
            im.verify()
        return True
    except (OSError,ValueError,SyntaxError): return False


def record_valid(path):
    """Un PNG sin metadatos confirmados no es una unidad de render completa."""
    try:
        data=json.loads(Path(path).read_text())
        return isinstance(data,dict) and type(data.get("denoising")) is bool
    except (OSError,ValueError,UnicodeError):
        return False


def cmd(*args):
    subprocess.run([str(x) for x in args],check=True)


def render(path,output,quality,device,blender,still_only=False,burn_captions=False):
    data=load(path); v=data["video"]
    dest=Path(output).resolve()/data["id"]/quality
    dest.mkdir(parents=True,exist_ok=True)
    blender=shutil.which(blender) or blender
    version=subprocess.check_output([blender,"--version"],text=True).splitlines()[0]
    src=b"".join(f.read_bytes() for f in sorted(BLENDER_DIR.glob("*.py")))+Path(__file__).read_bytes()
    status={"project":data["id"],"engine":"blender","quality":quality,"blender":version,
            "state":"rendering","shots":[],"final":None}
    state=dest/"status.json";atomic_json(state,status)
    clips=[]
    try:
        for s in data["shots"]:
            total=round(s["duration"]*v["fps"])
            # Los subtítulos se generan después del render; no alteran la escena 3D.
            visual={k:value for k,value in s.items() if k not in ("caption","caption_end_frame")}
            sig=hashlib.sha256(json.dumps([data["schema"],visual,v,quality,device,version],sort_keys=True).encode()+src).hexdigest()
            folder=dest/s["id"]/sig[:16];folder.mkdir(parents=True,exist_ok=True)
            frames=[1,round((1+total)/2),total] if still_only else list(range(1,total+1))
            frames=sorted(set(frames))
            item={"id":s["id"],"total_frames":total,"completed":0,"state":"rendering"}
            status["shots"].append(item);atomic_json(state,status)
            def frame_complete(f):
                return (frame_valid(folder/f"frame_{f:06d}.png",v)
                        and record_valid(folder/f"frame_{f:06d}.json"))
            missing=[f for f in frames if not frame_complete(f)]
            # Renders de lotes pequeños: cada PNG se confirma de forma atómica.
            for i in range(0,len(missing),12):
                group=missing[i:i+12]
                cmd(blender,"-b","--factory-startup","--python-exit-code","1","--python",BLENDER_DIR/"render_shot.py","--",
                    "--project",Path(path).resolve(),"--shot",s["id"],"--output",folder,"--quality",quality,
                    "--device",device,"--frames",",".join(map(str,group)),"--save-blend")
                if any(not frame_complete(f) for f in group):
                    raise RuntimeError("Blender no terminó el lote de forma válida")
                item["completed"]=sum(frame_complete(f) for f in frames)
                atomic_json(state,status)
            item["completed"]=len(frames)
            # Estado real, incluso al retomar una caché parcial.
            details=[]
            for f in frames:
                record=folder/f"frame_{f:06d}.json"
                if record.exists():
                    details.append(json.loads(record.read_text()))
            if details:
                item["render_settings"]=details[0]
            item["denoising_all_frames"]=len(details)==len(frames) and all(d["denoising"] for d in details)
            if not item["denoising_all_frames"]:
                item["quality_warning"]="Denoising no confirmado en todos los fotogramas; revisar ruido antes de aprobar."
            if still_only:
                thumbs=[]
                for f in frames:
                    with Image.open(folder/f"frame_{f:06d}.png") as im:
                        thumb=im.convert("RGB")
                        thumb.thumbnail((270,480) if v["height"]>v["width"] else (480,270))
                        thumbs.append((f,thumb))
                tw,th=thumbs[0][1].size
                sheet=Image.new("RGB",((tw+12)*len(thumbs)+12,th+48),(25,30,36))
                d=ImageDraw.Draw(sheet)
                for i,(f,thumb) in enumerate(thumbs):
                    x=12+i*(tw+12)
                    sheet.paste(thumb,(x,12))
                    d.text((x,th+20),f"{s['id']} | {(f-1)/v['fps']:.2f} s",fill=(240,240,240),font=ImageFont.load_default(size=16))
                sheet.save(folder/"review.jpg",quality=92)
                item["state"]="stills_ready";item["folder"]=str(folder);item["review"]=str(folder/"review.jpg");atomic_json(state,status)
                continue
            target=folder/"shot.mp4"
            if missing or not valid_video(target,v,total):
                tmp=folder/"shot.partial.mp4"
                cmd("ffmpeg","-v","error","-y","-framerate",v["fps"],"-start_number","1","-i",folder/"frame_%06d.png",
                    "-frames:v",total,"-c:v","libx264","-pix_fmt","yuv420p","-crf",16 if quality in ("review","final") else 18,"-movflags","+faststart",tmp)
                if not valid_video(tmp,v,total): raise RuntimeError("Clip inválido")
                tmp.replace(target)
            item["state"]="done" if missing else "cached";item["clip"]=str(target);clips.append(target)
            atomic_json(state,status)
        if still_only: status["state"]="stills_ready";return
        # Copia rutas relativas controladas para concatenar sin interpolación de comandos.
        assembly=dest/"assembly";assembly.mkdir(exist_ok=True)
        for i,c in enumerate(clips):
            shutil.copyfile(c,assembly/f"clip_{i:04d}.mp4")
        listing=assembly/"concat.txt"
        listing.write_text("\n".join(f"file 'clip_{i:04d}.mp4'" for i in range(len(clips)))+"\n")
        tmp=dest/"film.partial.mp4"
        cmd("ffmpeg","-v","error","-y","-f","concat","-safe","1","-i",listing,"-c","copy","-movflags","+faststart",tmp)
        if not valid_video(tmp,v,sum(x["total_frames"] for x in status["shots"])):raise RuntimeError("Montaje inválido")
        tmp.replace(dest/"film.mp4")
        status["final"]=str(dest/"film.mp4")
        captions=write_captions(data,dest) if data["schema"] in (2,3,4) else None
        if captions:
            status["captions"]=str(captions[0])
            if burn_captions:
                cap_tmp=dest/"captioned.partial.mp4"
                # Ruta relativa fija: evita escapar rutas arbitrarias en el filtro.
                subprocess.run(["ffmpeg","-v","error","-y","-i","film.mp4","-vf","ass=captions.ass",
                    "-c:v","libx264","-crf","16" if quality in ("review","final") else "18","-pix_fmt","yuv420p","-movflags","+faststart",cap_tmp.name],
                    cwd=dest,check=True)
                if not valid_video(cap_tmp,v,sum(x["total_frames"] for x in status["shots"])):
                    raise RuntimeError("Montaje con subtítulos inválido")
                cap_tmp.replace(dest/"captioned.mp4");status["captioned"]=str(dest/"captioned.mp4")
        status["state"]="done"
    except Exception as exc:
        status.update(state="error",error=str(exc));raise
    finally:
        atomic_json(state,status)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["validate","stills","render"])
    p.add_argument("--project",default="projects/blender_demo/project.json")
    p.add_argument("--output",default="renders")
    p.add_argument("--quality",choices=["preview","review","final"],default="preview")
    p.add_argument("--device",choices=["CPU","GPU"],default="CPU")
    p.add_argument("--blender",default=os.environ.get("BLENDER","blender"))
    p.add_argument("--captions",action="store_true",help="Crear también una copia MP4 con texto incrustado (FFmpeg + libass)")
    a=p.parse_args()
    if a.command=="validate": print(f"{len(load(a.project)['shots'])} planos Blender válidos")
    else: render(a.project,a.output,a.quality,a.device,a.blender,a.command=="stills",a.captions)


if __name__=="__main__": main()
