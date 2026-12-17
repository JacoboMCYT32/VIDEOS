"""Cámaras con continuidad de intención: escala, presentación, detalle y reacción."""
from mathutils import Vector
import bpy
from mountain_station import empty

def cinematic(scene,environment,mode,count,points):
    # Offset relativo al punto de interés. Movimiento deliberado, no mano temblorosa.
    if environment=='lighthouse':
        if mode=='sweep': key='wide';start=(3.65,-7.8,2.45);end=(2.85,-7.3,2.1);lens=62
        elif mode=='mechanism':key='detail';start=(2.1,-3.9,1.15);end=(1.6,-3.4,.75);lens=57
        else:key='person';start=(.65,-3.35,.48);end=(.45,-2.95,.34);lens=58
    else:
        if mode=='sweep':key='wide';start=(.31,-4.60,.64);end=(.05,-4.35,.48);lens=44
        elif mode=='mechanism':key='detail';start=(1.22,-2.45,.62);end=(.66,-2.23,.45);lens=54
        else:key='person';start=(.25,-2.45,.28);end=(.08,-2.08,.16);lens=58
    target=Vector(points[key]);cam=bpy.data.objects.new('Cámara V2.2 | '+mode,bpy.data.cameras.new('Óptica '+str(lens)+' mm'))
    bpy.context.collection.objects.link(cam);scene.camera=cam
    cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.lens=lens
    cam.data.dof.focus_object=empty('Foco '+mode,target)
    cam.data.dof.aperture_fstop=8;cam.data.dof.use_dof=False
    for frame,offset in ((1,start),(count,end)):
        cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame)
    return cam
