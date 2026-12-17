"""AI Film Studio V1: renderizador reproducible por escenas, sin servicios de pago."""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VERSION = "1.0"
ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$")
PALETTES = {
    "dawn": ((35, 49, 71), (238, 178, 125), (52, 70, 79), (37, 48, 52)),
    "hills": ((58, 103, 132), (192, 204, 177), (74, 112, 108), (44, 72, 70)),
    "dusk": ((27, 35, 61), (163, 93, 95), (52, 48, 75), (34, 38, 50)),
}


def load_project(path):
    p = json.loads(Path(path).read_text(encoding="utf-8"))
    if p.get("schema") != 1 or not ID.fullmatch(p.get("id", "")):
        raise ValueError("schema debe ser 1 e id debe ser seguro")
    v = p["video"]
    for k, low, high in (("width", 320, 3840), ("height", 180, 2160), ("fps", 12, 60)):
        if type(v.get(k)) is not int or not low <= v[k] <= high:
            raise ValueError(f"video.{k} fuera de rango")
    if v["width"] % 2 or v["height"] % 2:
        raise ValueError("Las dimensiones deben ser pares")
    seen = set()
    if not p["scenes"]:
        raise ValueError("No hay escenas")
    for s in p["scenes"]:
        key = s.get("id", "")
        if not ID.fullmatch(key) or key in seen:
            raise ValueError(f"ID invalido o duplicado: {key}")
        seen.add(key)
        if type(s.get("duration")) not in (float, int) or not 0 < s["duration"] <= 120:
            raise ValueError("Duracion de escena debe estar entre 0 y 120 s")
        if round(s["duration"] * v["fps"]) < 1:
            raise ValueError("Escena demasiado corta")
        if s["environment"] not in PALETTES or s["action"] not in ("walk", "look") or s["camera"] not in ("wide", "push", "track"):
            raise ValueError(f"Tipo de escena no admitido: {key}")
        if not isinstance(s.get("caption", ""), str):
            raise ValueError("caption debe ser texto")
    return p


def run(*args):
    subprocess.run([str(a) for a in args], check=True)


def valid_video(path, video, frames):
    if not path.is_file():
        return False
    try:
        info = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,nb_frames", "-of", "json", str(path)
        ], stderr=subprocess.DEVNULL))
        s = info["streams"][0]
        return (s["width"], s["height"], int(s["nb_frames"])) == (video["width"], video["height"], frames)
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError):
        return False


def signature(scene, video):
    raw = json.dumps([VERSION, scene, video], sort_keys=True).encode()
    return hashlib.sha256(raw + Path(__file__).read_bytes()).hexdigest()


def atomic_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def frame(scene, video, index, total):
    # Dibujo 2D original; coordenadas relativas para varias resoluciones.
    w, h = video["width"], video["height"]
    t = index / max(1, total - 1)
    sky, light, ridge, ground = PALETTES[scene["environment"]]
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        a = min(1, y / (h * .75))
        d.line((0, y, w, y), fill=tuple(round(i + (j-i)*a) for i,j in zip(sky, light)))
    def point(x, y):
        return (round(x*w), round(y*h))
    def polygon(points, color):
        d.polygon([point(*p) for p in points], fill=color)
    def line(points, color, thickness):
        d.line([point(*p) for p in points], fill=color, width=max(1, round(thickness*h)), joint="curve")
    def ellipse(x, y, rx, ry, color):
        d.ellipse((*point(x-rx,y-ry), *point(x+rx,y+ry)), fill=color)
    ellipse(.78, .28, .042, .042*w/h, light)
    shift = -.055*t if scene["camera"] == "track" else 0
    polygon([(-.2,.74),(.03+shift,.45),(.18+shift,.62),(.37+shift,.36),(.56+shift,.58),(.77+shift,.41),(1.2,.73),(1.2,1),(-.2,1)], ridge)
    polygon([(0,.78),(.21,.69),(.44,.75),(.67,.65),(1,.72),(1,1),(0,1)],ground)
    polygon([(0,.9),(.4,.76),(.58,.74),(.32,1),(0,1)],tuple(min(255,c+17) for c in ground))
    scale = .75 + .25*t if scene["camera"] == "push" else .86
    x = (.25 + .43*t) if scene["action"] == "walk" and scene["camera"] != "track" else .48
    feet = .81
    size = .32 * scale
    head_y = feet-size
    body_color = (19, 24, 28)
    ellipse(x, feet+.012, .052*scale,.013, (25,32,36))
    phase = 2*math.pi*index/video["fps"]*1.6
    swing = math.sin(phase)*.032*scale if scene["action"] == "walk" else 0
    bob = abs(math.sin(phase))*.008*scale if scene["action"] == "walk" else 0
    hip = feet-size*.38-bob
    neck = head_y+.024*scale*w/h*.88-bob
    ellipse(x,head_y-bob,.024*scale,.024*scale*w/h,body_color)
    line([(x,neck),(x,hip)],body_color,.014*scale)
    for sign in (-1,1):
        line([(x,hip),(x+sign*swing*.6,feet-size*.18),(x+sign*(.025*scale+swing),feet)],body_color,.012*scale)
        line([(x,neck+size*.04),(x-sign*(.028*scale+swing*.5),hip-size*.04)],body_color,.010*scale)
    # Cartelas inferiores discretas: el guion completo vive en el manifiesto.
    if scene.get("caption"):
        caption = scene["caption"]
        font = ImageFont.load_default(size=max(14,int(h*.031)))
        d.text((w//2, int(h*.92)), caption, font=font, fill=(244,240,224), anchor="mm", stroke_width=1, stroke_fill=(20,23,26))
    return im


def render_scene(scene, video, destination):
    total = round(scene["duration"] * video["fps"])
    w,h,fps = video["width"],video["height"],video["fps"]
    tmp = destination.with_name(destination.stem+".partial.mp4")
    proc = subprocess.Popen([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt",
        "yuv420p", "-movflags", "+faststart", str(tmp)
    ], stdin=subprocess.PIPE)
    try:
        for i in range(total):
            proc.stdin.write(frame(scene,video,i,total).tobytes())
        proc.stdin.close()
        if proc.wait() != 0 or not valid_video(tmp,video,total):
            raise RuntimeError("FFmpeg no produjo una escena valida")
        tmp.replace(destination)
    finally:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        tmp.unlink(missing_ok=True)


def render(project, output):
    for dep in ("ffmpeg", "ffprobe"):
        if not shutil.which(dep):
            raise RuntimeError(f"Falta {dep}; instala FFmpeg")
    output = Path(output).resolve() / project["id"]
    output.mkdir(parents=True, exist_ok=True)
    video = project["video"]
    status = {"project": project["id"], "version": VERSION, "state": "rendering", "scenes": [], "final": None}
    state_path = output / "status.json"
    atomic_json(state_path,status)
    concat = []
    try:
        for scene in project["scenes"]:
            key = scene["id"]
            dest, cache = output/f"{key}.mp4", output/f"{key}.json"
            total = round(scene["duration"]*video["fps"])
            sig = signature(scene,video)
            reusable = False
            if cache.is_file():
                try:
                    reusable = json.loads(cache.read_text())["signature"] == sig and valid_video(dest,video,total)
                except (OSError,ValueError,KeyError):
                    pass
            item = {"id":key,"state":"cached" if reusable else "rendering","frames":total}
            status["scenes"].append(item)
            atomic_json(state_path,status)
            if not reusable:
                render_scene(scene,video,dest)
                atomic_json(cache,{"signature":sig})
                item["state"]="done"
            concat.append(f"file '{key}.mp4'")
            atomic_json(state_path,status)
            print(f"{key}: {item['state']}", flush=True)
        listing = output/"concat.txt"
        listing.write_text("\n".join(concat)+"\n",encoding="utf-8")
        final = output/"film.mp4"
        tmp = output/"film.partial.mp4"
        run("ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","1","-i",listing,"-c","copy","-movflags","+faststart",tmp)
        if not valid_video(tmp,video,sum(s["frames"] for s in status["scenes"])):
            raise RuntimeError("El video final no supera la verificacion")
        tmp.replace(final)
        status.update(state="done",final=str(final))
        print(f"Video final: {final}",flush=True)
        return final
    except Exception as exc:
        status.update(state="error",error=str(exc))
        raise
    finally:
        atomic_json(state_path,status)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["validate","render","status"])
    parser.add_argument("--project",default="projects/demo/project.json")
    parser.add_argument("--output",default="renders")
    args=parser.parse_args()
    project=load_project(args.project)
    if args.command=="validate":
        print(f"{project['id']}: {len(project['scenes'])} escenas validas")
    elif args.command=="render":
        render(project,args.output)
    else:
        path=Path(args.output)/project["id"]/"status.json"
        print(path.read_text() if path.exists() else "Sin render previo")


if __name__=="__main__":
    main()
