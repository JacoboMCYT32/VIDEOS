"""Composición vertical: tres movimientos de cámara y foco configurable."""
import math
import bpy
from mathutils import Vector
from mountain_station import empty

def camera(scene, mode, count, subject, detail):
    subject=Vector(subject);detail=Vector(detail)
    cam=bpy.data.objects.new("Cámara | "+mode,bpy.data.cameras.new("Óptica cine"))
    bpy.context.collection.objects.link(cam);scene.camera=cam
    cam.data.sensor_fit="HORIZONTAL";cam.data.sensor_width=36
    if mode=="establish":
        target=subject; start=Vector((.8,-4.95,1.1));end=Vector((.5,-4.5,.9));lens=43;fstop=5.6
    elif mode=="macro":
        target=detail; start=Vector((.40,-2.65,.65));end=Vector((.17,-2.32,.48));lens=44;fstop=5.6
    else:
        target=subject; start=Vector((-1.65,-4.9,1.15));end=Vector((-.90,-4.8,.92));lens=43;fstop=5.6
    focus=empty("Foco | "+mode,target);cam.data.lens=lens
    cam.data.dof.use_dof=True;cam.data.dof.focus_object=focus;cam.data.dof.aperture_fstop=fstop
    for f,pos in [(1,start),(count,end)]:
        cam.location=target+pos
        cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.keyframe_insert("location",frame=f);cam.keyframe_insert("rotation_euler",frame=f)
    return cam
