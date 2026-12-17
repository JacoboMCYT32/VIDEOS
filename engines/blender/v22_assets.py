"""Biblioteca procedural original de producción: formas, materiales, utilería."""
import math
import bpy
from mathutils import Vector
from mountain_station import material, textured, box, sphere, rod, cone, light, empty, bevel


def mesh(name, verts, faces, mat, smooth=False):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
    if mat:data.materials.append(mat)
    for p in data.polygons:p.use_smooth=smooth
    return obj


def ring(name, loc, radius, tube, mat, rotation=(0,0,0), segments=48):
    bpy.ops.mesh.primitive_torus_add(major_segments=segments,minor_segments=8,
        location=loc,rotation=rotation,major_radius=radius,minor_radius=tube)
    obj=bpy.context.object;obj.name=name;obj.data.materials.append(mat)
    for f in obj.data.polygons:f.use_smooth=True
    return obj


def cylinder(name, loc, radius, depth, mat, vertices=48):
    obj=cone(name,loc,radius,radius,depth,mat,vertices)
    for p in obj.data.polygons:p.use_smooth=len(p.vertices)==4
    return obj


def curve(name, points, radius, mat):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=12
    sp=data.splines.new('POLY');sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*co,1)
    data.bevel_depth=radius;data.bevel_resolution=2
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj);data.materials.append(mat)
    return obj


def plaque(name, body, loc, size, color, rotation=(math.pi/2,0,0)):
    data=bpy.data.curves.new(name,'FONT');data.body=body;data.align_x='CENTER';data.align_y='CENTER'
    data.size=size;data.extrude=.0015;data.materials.append(color)
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
    obj.location=loc;obj.rotation_euler=rotation;return obj


def rock(name, loc, size, mat, rng):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=loc)
    obj=bpy.context.object;obj.name=name
    for v in obj.data.vertices:v.co*=rng.uniform(.80,1.16)
    obj.scale=size;obj.rotation_euler=(rng.random(),rng.random(),rng.random()*math.tau)
    obj.data.materials.append(mat);return obj


def ship(name, loc, scale, mats):
    """Maqueta civil de una pequeña embarcación, sin recursos externos."""
    hull,deck,trim,glass=mats
    root=empty(name,loc);root.scale=(scale,)*3
    def add(obj):obj.parent=root;return obj
    verts=[(-.38,-1,0),(.38,-1,0),(.49,.65,0),(0,1.35,0),(-.49,.65,0),
           (-.25,-.85,-.23),(.25,-.85,-.23),(.32,.58,-.23),(0,1.04,-.16),(-.32,.58,-.23)]
    add(mesh(name+' | casco',verts,[(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(5,6,7,8,9),(0,4,3,2,1)],hull))
    add(box('Cubierta', (0,-.08,.03),(.67,1.54,.08),deck,.05))
    add(box('Cabina',(0,-.36,.32),(.54,.62,.53),trim,.06))
    add(box('Parabrisas',(0,-.018,.4),(.45,.022,.22),glass,.015))
    add(box('Cubierta cabina',(0,-.36,.61),(.65,.73,.07),deck,.025))
    add(rod('Mástil',(0,-.43,.65),(0,-.43,1.05),.025,trim))
    return root
