"""Ejecutar en el Python incluido en Blender; no requiere add-ons ni assets externos."""
import argparse
import json
import sys
import time
from pathlib import Path
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mountain_station import build as build_v1
from v2_scenes import build as build_v2
from v22_scenes import build as build_v22
from v23_quality import configure
from v25_scenes import build as build_v25

p=argparse.ArgumentParser()
p.add_argument("--project",required=True)
p.add_argument("--shot",required=True)
p.add_argument("--output",required=True)
p.add_argument("--quality",choices=["preview","review","final"],default="preview")
p.add_argument("--device",choices=["CPU","GPU"],default="CPU")
p.add_argument("--frames",required=True,help="Lista de fotogramas que faltan")
p.add_argument("--save-blend",action="store_true")
args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
project=json.loads(Path(args.project).read_text())
shot=next(s for s in project["shots"] if s["id"]==args.shot)
v=project["video"]; count=round(shot["duration"]*v["fps"])
scene=build_v25(shot,count,v["fps"]) if project["schema"]==4 else ({1:build_v1,2:build_v2,3:build_v22}[project["schema"]])(shot,count)
scene.render.engine="CYCLES"
# Conserva el preset rápido; V2 dispone de perfiles de revisión y entrega.
profiles={"preview":(16,.08),"review":(96,.025),"final":(128,.01)}
samples,threshold=profiles[args.quality]
if project["schema"]==1 and args.quality=="final": samples=64
scene.cycles.samples=samples
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=threshold
if project["schema"] in (2,3):
    # Nitidez para explicación visual. El desenfoque es una decisión del plano.
    scene.camera.data.dof.use_dof=shot.get("dof",False)
    if scene.camera.data.dof.use_dof:
        scene.camera.data.dof.aperture_fstop=8.0
if project["schema"]==4: samples,threshold=configure(scene,shot,args.quality)
scene.cycles.use_denoising=True
scene.cycles.device="CPU"
backend_name="CPU";device_names=[]
if args.device=="GPU":
    prefs=bpy.context.preferences.addons["cycles"].preferences
    enabled=False
    for backend in ("OPTIX","CUDA","HIP","ONEAPI","METAL"):
        try:
            prefs.compute_device_type=backend
            prefs.get_devices()
            if any(d.type==backend for d in prefs.devices):
                for d in prefs.devices: d.use=(d.type==backend)
                scene.cycles.device="GPU";enabled=True;backend_name=backend;device_names=[d.name for d in prefs.devices if d.use];break
        except (TypeError,RuntimeError): pass
    if not enabled: raise RuntimeError("GPU de Cycles no disponible; utiliza CPU explícitamente")
scene.render.resolution_x=v["width"];scene.render.resolution_y=v["height"]
scene.render.resolution_percentage=100;scene.render.fps=v["fps"]
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB"
scene.render.threads_mode="FIXED";scene.render.threads=4
scene.frame_start=1;scene.frame_end=count
output=Path(args.output).resolve();output.mkdir(parents=True,exist_ok=True)
if args.save_blend and not (output/"shot.blend").exists():
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"shot.blend"))
# Registra si el denoiser realmente funcionó; el fallback no equivale a final aprobado.
if args.frames:
    for f in map(int,args.frames.split(",")):
        if not 1<=f<=count: raise ValueError("Fotograma fuera de rango")
        scene.frame_set(f)
        tmp=output/f".frame_{f:06d}.tmp.png"
        scene.render.filepath=str(tmp)
        started=time.perf_counter()
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as exc:
            if not scene.cycles.use_denoising or "denoise" not in str(exc).lower(): raise
            print("Denoiser no disponible: render sin reducción de ruido",flush=True)
            scene.cycles.use_denoising=False
            bpy.ops.render.render(write_still=True)
        tmp.replace(output/f"frame_{f:06d}.png")
        info={"profile":args.quality,"samples_max":samples,"adaptive_threshold":threshold,
              "denoising":bool(scene.cycles.use_denoising),"camera_dof":bool(scene.camera.data.dof.use_dof),
              "device":args.device,"backend":backend_name,"devices":device_names,
              "elapsed_seconds":round(time.perf_counter()-started,3),"lens_mm":scene.camera.data.lens,
              "exposure":scene.view_settings.exposure,"filter_width":scene.cycles.filter_width,
              "resolution":[v["width"],v["height"]],"look":scene.view_settings.look}
        info_tmp=output/f".frame_{f:06d}.json.tmp"
        info_tmp.write_text(json.dumps(info,indent=2)+"\n")
        info_tmp.replace(output/f"frame_{f:06d}.json")
