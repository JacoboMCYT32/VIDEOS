"""Activos originales de entorno y maquinaria, parametrizados sin descargas."""
import math
import bpy
from mountain_station import box,sphere,rod,cone,empty
from v22_assets import mesh,ring,cylinder,curve
from v31_gear import outline

def beam(name,a,b,width,mat):
    from mathutils import Vector
    a,b=Vector(a),Vector(b);d=b-a
    obj=box(name,(a+b)/2,(width,width,d.length),mat,min(.025,width/8))
    obj.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return obj

def pine(name,loc,height,mats):
    bark,foliage,tip=mats
    x,y,z=loc
    rod(name+' tronco',(x,y,z),(x,y,z+height*.83),height*.055,bark)
    for i in range(3):
        cone(name+' copa',(x,y,z+height*(.43+.19*i)),height*(.28-.058*i),.035,height*.49,foliage if i<2 else tip,12)

def crate(name,loc,size,mats):
    wood,iron=mats;x,y,z=loc
    root=empty(name,loc);root.scale=(size,)*3
    def add(o):o.parent=root;return o
    add(box('Caja tablones',(0,0,.28),(.60,.46,.56),wood,.024))
    for u in (-.22,.22):
        add(box('Refuerzo',(u,-.24,.28),(.065,.035,.57),iron,.008))
    for zz in (.15,.31,.47):add(box('Junta caja',(0,-.238,zz),(.56,.009,.012),iron,0))
    return root

def wheel(name,loc,radius,wood,metal,count,turns=.55):
    """Rueda de paletas ilustrativa con eje horizontal; transforma un conjunto entero."""
    root=empty(name,loc)
    def add(o):o.parent=root;return o
    for yy in (-.26,.26):
        add(ring('Llanta madera',(0,yy,0),radius,.075,wood,(math.pi/2,0,0),48))
        add(ring('Aro hierro',(0,yy*1.08,0),radius*.92,.028,metal,(math.pi/2,0,0),48))
    for i in range(12):
        a=math.tau*i/12;x=radius*math.sin(a);z=radius*math.cos(a)
        add(beam('Radio rueda',(0,-.25,0),(x,-.25,z),.105,wood))
        add(beam('Radio posterior',(0,.25,0),(x,.25,z),.095,wood))
        paddle=box('Paleta agua',(x*.89,0,z*.89),(.36,.59,.082),wood,.02)
        paddle.rotation_euler.y=a;add(paddle)
        add(sphere('Remache',(x,-.33,z),(.035,.023,.035),metal))
    add(rod('Eje rueda',(0,-.49,0),(0,.5,0),.15,metal))
    for frame,a in ((1,0),(count,math.tau*turns)):
        root.rotation_euler.y=a;root.keyframe_insert('rotation_euler',frame=frame)
    return root

def gear(name,loc,pitch,teeth,depth,mat,count,turns,offset=0):
    """Malla cerrada: tapas trianguladas y biselado solo en cantos físicos."""
    contour=outline(pitch,teeth);n=len(contour)
    verts=[(x,y,z) for y in (-depth/2,depth/2) for x,z in contour]
    verts.extend(((0,-depth/2,0),(0,depth/2,0)))
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend(((2*n,j,i),(2*n+1,i+n,j+n),(i,j,n+j,n+i)))
    ob=mesh(name,verts,faces,mat);ob.location=loc
    b=ob.modifiers.new("Cantos dientes","BEVEL");b.width=.005;b.segments=3
    b.limit_method='ANGLE';b.angle_limit=.35
    # Normal de cada cara explícita: evita ponderaciones extrañas en tapas.
    for frame,a in ((1,offset),(count,offset+math.tau*turns)):
        ob.rotation_euler.y=a;ob.keyframe_insert('rotation_euler',frame=frame)
    # Velocidad y fase relacionadas por número de dientes, sin aceleración diferencial.
    for fc in ob.animation_data.action.fcurves:
        for point in fc.keyframe_points:point.interpolation='LINEAR'
    return ob

def ripple(name,x,y,z,length,mat,count,phase):
    o=curve(name,[(x+length*i/8,y+.035*math.sin(i/8*math.tau+phase),z) for i in range(9)],.018,mat)
    # Movimientos lineales sin saltar durante el plano.
    for frame,dx in ((1,0),(count,.30)):
        o.location.x=dx;o.keyframe_insert('location',frame=frame)
    return o
