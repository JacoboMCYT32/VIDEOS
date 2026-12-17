"""Dos escenarios originales de ciencia y un mecanismo óptico ilustrativo."""
import math
import random
import bpy
from mountain_station import material,textured,box,sphere,cone,rod,light
from v2_character import make_character
from v2_camera import camera


def torus(name,loc,major,minor,mat,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=12,location=loc,rotation=rotation,major_radius=major,minor_radius=minor)
    o=bpy.context.object;o.name=name;o.data.materials.append(mat)
    for f in o.data.polygons:f.use_smooth=True
    return o


def prism(loc,mat):
    x,y,z=loc; w=.35
    verts=[(x+dx,y+dy,z+dz) for dy in (-.26,.26) for dx,dz in ((-w,0),(w,0),(0,.63))]
    mesh=bpy.data.meshes.new("Prisma triangular");mesh.from_pydata(verts,[],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]);mesh.update()
    o=bpy.data.objects.new("Prisma óptico",mesh);bpy.context.collection.objects.link(o);mesh.materials.append(mat)
    return o


def optical_bench(origin, count):
    x,y,z=origin
    def P(a,b,c):return (x+a,y+b,z+c)
    brass=material("Latón cepillado",(.54,.29,.08),.28,.73)
    metal=material("Acero oscuro",(.06,.095,.13),.33,.65)
    glass=material("Vidrio didáctico",(.22,.62,.76),.16,.13)
    p=glass.node_tree.nodes["Principled BSDF"];p.inputs["Transmission Weight"].default_value=.48;p.inputs["IOR"].default_value=1.45
    ivory=material("Luz blanca",(1,.88,.65),.23,0,4)
    box("Base instrumental",P(0,0,.03),(2.7,.86,.14),metal,.06)
    for a in (-1.18,1.18):
        for b in (-.31,.31):sphere("Tornillo",P(a,b,.12),(.045,.045,.025),brass)
    rod("Riel óptico",P(-1.25,0,.16),P(1.25,0,.16),.045,brass)
    box("Soporte emisor",P(-1.14,0,.32),(.27,.32,.36),metal)
    rod("Carcasa lámpara",P(-1.38,0,.47),P(-.95,0,.47),.15,brass)
    rod("Lente luminosa",P(-.95,0,.47),P(-.92,0,.47),.105,ivory)
    prism(P(-.02,0,.23),glass)
    # Esquema visual, no simulación física: rayos visibles por claridad educativa.
    rod("Rayo incidente",P(-.92,0,.47),P(-.16,0,.47),.018,ivory)
    colors=[(1,.045,.025),(1,.28,.01),(1,.72,.035),(.07,1,.17),(.035,.45,1),(.37,.08,1)]
    for j,color in enumerate(colors):
        m=material("Espectro "+str(j),color,.28,0,3.0)
        beam=rod("Rayo refractado "+str(j),P(.18,0,.44),P(1.08,0,.39+j*.09),.018,m)
        # Intensidad animada en lugar de alterar las trayectorias.
        p=m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for f,value in [(1,1.2),(max(2,count//2),4.2),(count,3.0)]:
            p.default_value=value;p.keyframe_insert("default_value",frame=f)
    box("Pantalla",P(1.18,.025,.56),(.07,.48,.75),material("Pantalla mate",(.7,.67,.54),.83),.02)
    light("Lámpara en el banco","POINT",P(-.92,-.08,.52),(1,.58,.21),24,.22)
    return P(0,0,.48)


def workshop(shot,count):
    rng=random.Random(shot["seed"])
    wood=textured("Roble",(.32,.14,.055),.58,9)
    wall=material("Pared verde gris",(.105,.22,.21),.82)
    cream=material("Papel crema",(.82,.67,.45),.78)
    black=material("Hierro",(.052,.075,.082),.45,.55)
    floor=textured("Baldosas arena",(.32,.29,.23),.78,25)
    line=material("Juntas",(.085,.11,.10),.9)
    box("Suelo base",(0,0,-.15),(16,20,.25),floor)
    for x in range(-6,7):
        box("Junta piso",(x,0,-.018),(.014,18,.007),line,0)
    for y in range(-7,8):box("Junta piso",(0,y,-.018),(13,.014,.007),line,0)
    box("Pared trasera",(0,3.3,4.0),(18,.22,8.1),wall)
    box("Panel inferior",(0,3.13,.45),(14,.14,.9),wood)
    box("Estante posterior",(-2.8,2.76,1.8),(3.15,.55,3.4),wood)
    for z in (.5,1.25,2,2.75,3.4):
        box("Repisa",(-2.8,2.39,z),(3.15,.72,.10),wood)
    paints=[material("Cerámica "+str(i),c,.42) for i,c in enumerate([(.55,.24,.08),(.12,.41,.55),(.71,.52,.25),(.14,.28,.18)])]
    for z in (.55,1.30,2.05,2.8):
        for j in range(8):
            a=-4.08+j*.36;h=rng.uniform(.16,.42);m=rng.choice(paints)
            if j%3==0:
                cone("Frasco",(a,2.35,z+h/2),.095,.085,h,m)
                cone("Tapón",(a,2.35,z+h+.025),.07,.07,.05,cream)
            else:box("Libro",(a,2.37,z+h/2),(.17,.21,h),m,.013)
    # Ventanal geométrico y mapas originales de trabajo.
    window=material("Ventana azul",(.32,.58,.75),.3,0,.6)
    box("Marco ventana",(1.4,3.09,2.4),(2.6,.18,2.55),black,.075)
    box("Cristal ventana",(1.4,2.98,2.4),(2.42,.06,2.36),window,.015)
    for k in range(3):box("Barra ventana",(.59+k*.81,2.92,2.4),(.045,.06,2.4),black)
    box("Travesaño",(1.4,2.92,2.4),(2.44,.06,.05),black)
    # Mesa de laboratorio.
    box("Mesa top",(.70,-.02,.92),(3.0,1.25,.15),wood,.06)
    for a in (-.57,1.97):
        for b in (-.51,.48):box("Pata mesa",(a,b,.45),(.12,.13,.88),black)
    detail=optical_bench((.70,-.04,1.02),count)
    for j in range(3):
        book=box("Cuaderno",(.34+j*.10,-.46,1.06+j*.035),(.36,.21,.028),paints[j],.01);book.rotation_euler.z=.08*j
    hero=make_character((-1.25,-.36,0),count,shot["action"])
    # Luminarias y ambiente cálido/neutro; ventana azul como relleno.
    light("Ventana suave","AREA",(1.35,2.8,3.6),(.58,.78,1),400,3,(0,0,1))
    light("Luz principal","AREA",(-3,-4,5),(1,.82,.58),650,4,(0,0,1.2))
    light("Relleno frontal","AREA",(3,-4,3),(.78,.88,1),230,3,(0,0,1))
    light("Contra","AREA",(2,1,4),(1,.58,.22),480,2,(0,0,1))
    return (0,-.04,1.35),detail


def gallery(shot,count):
    slate=textured("Piedra azul",(.075,.12,.18),.76,14)
    trim=material("Latón galería",(.41,.22,.065),.34,.55)
    white=material("Paneles galería",(.33,.39,.42),.72)
    blue=material("Luz arquitectura",(.055,.44,.8),.25,0,2)
    box("Piso galería",(0,0,-.15),(20,20,.26),slate)
    box("Muro profundo",(0,4,4),(18,.3,8.1),slate)
    box("Cornisa galería",(0,3.7,4.93),(16,.28,.16),trim)
    for x in range(-6,7,2):
        box("Pilastro",(x,3.76,2.7),(.15,.18,5.4),trim)
        box("Luz pilastro",(x+.11,3.64,2.6),(.042,.05,4.5),blue)
    for x in (-3.0,3.0):
        box("Base exposición",(x,1.65,.43),(1.28,1.1,.87),white,.08)
        torus("Anillo científico",(x,1.65,1.56),.48,.045,trim,(math.pi/2,0,0))
        sphere("Modelo esférico",(x,1.65,1.56),(.31,.31,.31),blue)
    box("Pedestal principal",(.55,0,.43),(2.96,1.10,.87),white,.13)
    box("Remate pedestal",(.55,0,.87),(3.1,1.22,.12),trim,.04)
    detail=optical_bench((.55,0,.95),count)
    make_character((-1.28,-.25,0),count,shot["action"])
    light("Principal galería","AREA",(-3,-4,4),(1,.82,.64),900,4,(0,0,1))
    light("Relleno azul","AREA",(4,-2,3),(.28,.65,1),650,4,(0,0,1))
    light("Recorte galería","AREA",(1,2,4),(.32,.66,1),1000,2,(0,0,1))
    return (0,0,1.30),detail


def build(shot,count):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new("Ambiente");scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.10,.15,.19,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.34
    subject,detail={"workshop":workshop,"gallery":gallery}[shot["scene"]](shot,count)
    camera(scene,shot["camera"],count,subject,detail)
    scene.view_settings.view_transform="AgX"
    return scene
