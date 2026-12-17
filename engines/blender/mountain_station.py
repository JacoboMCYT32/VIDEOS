"""Escena 3D original: una miniatura montañosa con cámara y personaje animados."""
import math
import random
from mathutils import Vector
import bpy


def material(name, color, roughness=.45, metal=0, glow=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=roughness
    p.inputs["Metallic"].default_value=metal
    if glow:
        p.inputs["Emission Color"].default_value=(*color,1)
        p.inputs["Emission Strength"].default_value=glow
    return m


def textured(name, color, roughness, scale=8):
    m=material(name,color,roughness)
    n=m.node_tree.nodes; l=m.node_tree.links; p=n.get("Principled BSDF")
    noise=n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=scale
    ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(*(c*.66 for c in color),1)
    ramp.color_ramp.elements[1].color=(*(min(1,c*1.28) for c in color),1)
    bump=n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.24
    bump.inputs["Distance"].default_value=.075
    l.new(noise.outputs["Fac"],ramp.inputs[0]); l.new(ramp.outputs["Color"],p.inputs["Base Color"])
    l.new(noise.outputs["Fac"],bump.inputs["Height"]); l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m


def apply(obj, name, mat):
    obj.name=name
    if mat: obj.data.materials.append(mat)
    return obj


def bevel(obj, amount=.035):
    b=obj.modifiers.new("Cantos suaves","BEVEL"); b.width=amount; b.segments=3
    obj.modifiers.new("Normales","WEIGHTED_NORMAL")
    return obj


def box(name, loc, size, mat, rounding=.035):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    apply(o,name,mat)
    return bevel(o,rounding) if rounding else o


def sphere(name, loc, size, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc)
    o=bpy.context.object; o.scale=size; apply(o,name,mat)
    for f in o.data.polygons: f.use_smooth=True
    return o


def cone(name, loc, r1, r2, depth, mat, vertices=20):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r1,radius2=r2,depth=depth,location=loc)
    return apply(bpy.context.object,name,mat)


def rod(name, a, b, radius, mat):
    a,b=Vector(a),Vector(b)
    d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=radius,depth=d.length,location=(a+b)/2)
    o=apply(bpy.context.object,name,mat); o.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    for f in o.data.polygons: f.use_smooth=True
    return o


def light(name,typ,loc,color,power,size,aim=None):
    d=bpy.data.lights.new(name,type=typ); d.energy=power; d.color=color
    if typ=="AREA": d.shape="DISK"; d.size=size
    if typ=="POINT": d.shadow_soft_size=size
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc
    if aim is not None: o.rotation_euler=(Vector(aim)-o.location).to_track_quat("-Z","Y").to_euler()
    return o


def empty(name,loc,parent=None):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o)
    if parent: o.parent=parent
    o.location=loc
    return o


def local_part(obj,parent):
    obj.parent=parent
    return obj


def character(loc, mats, count):
    dark,jacket,face=mats
    root=empty("FIGURA | desplazamiento",loc)
    local_part(sphere("Cabeza",(0,0,1.59),(.19,.17,.20),face),root)
    local_part(rod("Cuello",(0,0,1.31),(0,0,1.48),.077,dark),root)
    local_part(sphere("Chaqueta",(0,0,1.10),(.225,.14,.30),jacket),root)
    local_part(sphere("Mochila",(0,.13,1.12),(.16,.125,.23),dark),root)
    for x in (-.07,.07):
        local_part(sphere("Ojo",(x,-.151,1.62),(.019,.014,.019),dark),root)
    pivots=[]
    for sign in (-1,1):
        hip=empty("Cadera "+str(sign),(sign*.12,0,.86),root)
        local_part(rod("Muslo",(0,0,0),(0,0,-.38),.069,dark),hip)
        knee=empty("Rodilla",(0,0,-.38),hip)
        local_part(rod("Pierna",(0,0,0),(0,0,-.32),.062,dark),knee)
        local_part(sphere("Bota",(0,-.046,-.36),(.096,.145,.079),dark),knee)
        shoulder=empty("Hombro",(sign*.23,0,1.29),root)
        local_part(rod("Brazo",(0,0,0),(sign*.06,0,-.28),.054,jacket),shoulder)
        local_part(rod("Antebrazo",(sign*.06,0,-.28),(sign*.04,-.02,-.49),.047,dark),shoulder)
        local_part(sphere("Mano",(sign*.04,-.02,-.51),(.059,.054,.062),face),shoulder)
        pivots.append((sign,hip,knee,shoulder))
    for i in range(1,count+1):
        t=(i-1)/max(1,count-1); phase=t*math.tau*2
        root.location=(loc[0]+1.4*t,loc[1],loc[2]+.035*abs(math.sin(phase)))
        root.rotation_euler.z=math.pi/2
        root.keyframe_insert("location",frame=i); root.keyframe_insert("rotation_euler",frame=i)
        for sign,hip,knee,shoulder in pivots:
            hip.rotation_euler.x=.36*sign*math.sin(phase)
            knee.rotation_euler.x=max(0,.50*sign*math.sin(phase))
            shoulder.rotation_euler.x=-.30*sign*math.sin(phase)
            for obj in (hip,knee,shoulder): obj.keyframe_insert("rotation_euler",frame=i)
    return root


def build(shot, count):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene; rng=random.Random(shot["seed"])
    night=(.026,.061,.10); snow=(.57,.71,.77)
    stone=textured("Piedra granulada",(.10,.16,.20),.87,12)
    white=textured("Nieve",snow,.72,20)
    ground=textured("Tierra fria",(.095,.139,.155),.9,8)
    wood=textured("Madera oscura",(.18,.082,.037),.55,8)
    teal=material("Esmalte azul",(.065,.28,.31),.32,.25)
    roof=material("Cubierta oxido",(.29,.075,.035),.37,.42)
    black=material("Metal grafito",(.043,.062,.072),.32,.65)
    warm=material("Cristal ambar",(.98,.42,.10),.24,0,3)
    ivory=material("Marfil",(.79,.67,.49),.55)
    pine=material("Pino",(.034,.15,.12),.88)
    sky=material("Fondo",night,.92)
    # Diorama con superficie, camino y desniveles.
    box("Plataforma",(0,0,-.44),(13,9,.8),stone,.22)
    box("Superficie",(0,0,-.025),(12.8,8.8,.15),ground,.14)
    box("Sendero",(-.5,-1.55,.07),(8.2,1.4,.12),white,.10)
    box("Suelo infinito",(0,0,-.91),(200,200,.2),sky,0)
    for i in range(16):
        x=rng.uniform(-6,6); y=rng.uniform(2.5,4.0)
        h=rng.uniform(.8,2.5); r=rng.uniform(.8,1.75)
        cone("Montaña",(x,y,h/2),r,.05,h,stone,7)
        cone("Cima nevada",(x,y,h*.82),r*.36,.02,h*.38,white,7)
    for i in range(30):
        x=rng.uniform(-6,6); y=rng.uniform(-3.8,3.6)
        if abs(x-1)<2.5 and y>-2.7 or -2.3<y<-.8: continue
        h=rng.uniform(.48,1.40)
        cone("Tronco",(x,y,.19),.055,.05,.38,wood,10)
        for k in range(3):
            cone("Ramas",(x,y,.30+h*(.22+k*.20)),h*(.31-k*.07),.018,h*.45,pine,11)
    # Estación original, materiales con separación cromática, luz interior.
    box("Zócalo",(1,.8,.21),(3.5,2.7,.40),stone,.08)
    box("Estación",(1,.8,1.27),(3.22,2.42,1.9),teal,.10)
    for sx in (-1,1):
        b=box("Tejado",(1+sx*.82,.8,2.31),(1.96,2.89,.18),roof,.05)
        b.rotation_euler.y=sx*.34
    for x in (-.12,1.28,2.12):
        box("Marco frontal",(x,-.435,1.46),(.69,.10,.85),black,.045)
        box("Ventana iluminada",(x,-.50,1.46),(.54,.05,.69),warm,.015)
        box("División",(x,-.54,1.46),(.038,.035,.69),black,.008)
    box("Puerta",(.59,-.46,.87),(.58,.13,1.13),wood,.04)
    box("Porche",(1,-.91,.40),(3.20,1.0,.13),wood,.04)
    for i in range(5): box("Escalón",(1,-1.20-i*.13,.29-i*.04),(1.0,.25,.08),wood,.025)
    box("Chimenea",(2.02,1.32,2.65),(.35,.35,1.03),stone,.04)
    box("Letrero",(1,-.51,2.03),(1.30,.085,.24),black,.025)
    data=bpy.data.curves.new("Texto estación","FONT");data.body="ESTACIÓN 07"; data.align_x="CENTER"; data.align_y="CENTER"
    data.size=.15; data.extrude=.002; data.materials.append(ivory)
    text=bpy.data.objects.new("Texto estación",data);bpy.context.collection.objects.link(text)
    text.location=(1,-.57,2.03); text.rotation_euler=(math.pi/2,0,0)
    for x in (-4.7,3.65):
        rod("Poste",(x,-.85,.1),(x,-.85,1.75),.045,black)
        box("Farol",(x,-.85,1.75),(.26,.25,.34),warm,.065)
        cone("Cubierta farol",(x,-.85,1.98),.21,0,.18,black,12)
        light("Luz de farol","POINT",(x,-.85,1.74),(1,.38,.12),40,.22)
    for i in range(15):
        x=rng.uniform(-5.7,5.7); y=rng.choice([-2.25,-.8])+rng.uniform(-.1,.1)
        sphere("Piedra sendero",(x,y,.1),(rng.uniform(.06,.15),.09,.07),stone)
    jacket=material("Abrigo naranja",(.88,.23,.055),.55)
    face=material("Rostro tostado",(.65,.42,.24),.55)
    hero=character((-3.15,-1.62,.14),(black,jacket,face),count)
    # Iluminación motivada y óptica: azul noche frente a tungsteno cálido.
    scene.world=bpy.data.worlds.new("Cielo nocturno");scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(*night,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.30
    light("Luna azul","AREA",(-4,2,7),(.27,.54,1),1400,5,(0,0,0))
    light("Luz recorte","AREA",(5,3,5),(.18,.77,1),1050,3,(0,0,1))
    light("Relleno tungsteno","AREA",(0,-5,4),(1,.53,.26),750,4,(0,0,1))
    light("Interior cálido","POINT",(1,-.9,1.55),(1,.40,.12),70,.45)
    focus=empty("Foco cámara",(-.9,-.4,1.12))
    camera=bpy.data.objects.new("Cámara principal",bpy.data.cameras.new("Cine 42mm"))
    bpy.context.collection.objects.link(camera);scene.camera=camera
    camera.data.lens=43; camera.data.dof.use_dof=True;camera.data.dof.focus_object=focus;camera.data.dof.aperture_fstop=3.5
    for f,coords,look in [(1,(9.2,-12.5,7.3),(0,0,1.1)),(count,(7.2,-11.2,5.9),(-.35,-.15,1.17))]:
        camera.location=coords;camera.rotation_euler=(Vector(look)-camera.location).to_track_quat("-Z","Y").to_euler()
        camera.keyframe_insert("location",frame=f);camera.keyframe_insert("rotation_euler",frame=f)
    scene.view_settings.view_transform="AgX"
    scene.use_nodes=True
    nodes=scene.node_tree.nodes;nodes.clear()
    inp=nodes.new("CompositorNodeRLayers")
    glow=nodes.new("CompositorNodeGlare");glow.glare_type="FOG_GLOW";glow.threshold=1.5;glow.quality="HIGH";glow.mix=-.85
    out=nodes.new("CompositorNodeComposite")
    scene.node_tree.links.new(inp.outputs["Image"],glow.inputs["Image"])
    scene.node_tree.links.new(glow.outputs["Image"],out.inputs["Image"])
    return scene
