"""Valle y molino: escenarios originales con continuidad de materiales y cast."""
import math,random
import bpy
from mathutils import Vector
from mountain_station import box,sphere,rod,cone,light,material,textured,empty
from v22_assets import mesh,cylinder,ring,curve,rock,plaque
from v22_scenes import build as old_build,world
from v22_character import actor
from v25_library import beam,pine,crate,wheel,gear,ripple
from v31_gear import LARGE_PITCH,SMALL_PITCH,LARGE_TEETH,SMALL_TEETH,CENTER_DISTANCE,SMALL_OFFSET,ADDENDUM

def palette():
    return {k:textured(k,c,r,s) for k,c,r,s in [
        ('stone',(.34,.32,.25),.82,13),('plaster',(.73,.63,.44),.76,19),
        ('wood',(.22,.105,.042),.66,13),('roof',(.34,.105,.07),.76,14),
        ('grass',(.15,.29,.12),.93,18),('path',(.43,.32,.18),.84,24),
        ('floor',(.26,.15,.073),.72,13)]}|{
        'iron':material('Hierro bruñido',(.085,.12,.14),.35,.65),
        'brass':material('Latón cálido',(.53,.33,.08),.31,.65),
        'water':textured('Agua verde mineral',(.045,.24,.26),.24,6),
        'foam':material('Reflejo agua',(.58,.82,.76),.4,.05),
        'glass':material('Ventana azul',(.19,.39,.46),.24,.25),
        'pine':material('Pino oscuro',(.062,.20,.12),.88),
        'pine2':material('Pino nuevo',(.14,.34,.16),.85),
        'lamp':material('Cristal lámpara',(1,.64,.23),.32,0,3),
        'cream':material('Papel y tela',(.81,.72,.49),.8)}

def exterior(shot,count,fps,m):
    rng=random.Random(shot['seed']);scene=bpy.context.scene
    world(scene,(.30,.46,.62),.57)
    # Valle dividido en orillas y cauce, sin bloque flotante.
    box('Suelo valle',(0,6,-.35),(70,70,.35),m['stone'],0)
    box('Orilla molino',(0,4.9,.04),(26,11,.32),m['grass'],.12)
    box('Orilla cercana',(0,-5.35,.02),(26,4.9,.30),m['grass'],.12)
    box('Río corriente',(0,-1.80,-.10),(28,2.52,.16),m['water'],.035)
    for i in range(36):
        x=rng.uniform(-9,9);y=rng.choice([-.53,-3.06])
        rock('Piedra ribera',(x,y,.055),(.25+rng.random()*.2,.17+rng.random()*.18,.14+rng.random()*.1),m['stone'],rng)
    for i in range(24):
        ripple('Corriente',rng.uniform(-7,6),rng.uniform(-2.73,-.90),-.007,rng.uniform(.25,.8),m['foam'],count,i)
    # Molino de mampostería, entramado a la vista y tejado a dos aguas.
    x,y=-.7,1.13
    box('Cimiento molino',(x,y,.27),(3.66,2.57,.38),m['stone'],.07)
    box('Piedra planta baja',(x,y,.89),(3.44,2.37,1.04),m['stone'],.06)
    box('Fachada encalada',(x,y,2.03),(3.44,2.37,1.35),m['plaster'],.05)
    for xx in (-2.34,-.70,.93):
        box('Viga vertical',(xx,-.102,1.93),(.14,.16,1.64),m['wood'],.025)
    for zz in (1.42,2.64):
        box('Viga fachada',(x,-.12,zz),(3.50,.15,.14),m['wood'],.021)
    for sx in (-1,1):
        beam('Diagonal entramado',(x+sx*.16,-.215,1.49),(x+sx*1.56,-.215,2.59),.115,m['wood'])
    # Gable end at front/rear; roof as two sloped surfaces.
    for yy in (-.08,2.34):
        ob=mesh('Hastial',[(x-1.74,yy,2.70),(x+1.74,yy,2.70),(x,yy,3.75)],[(0,1,2)],m['plaster'])
        ob.modifiers.new('Grosor','SOLIDIFY').thickness=.09
        for sign in (-1,1):beam('Cabio',(x,-.16 if yy<0 else 2.42,3.76),(x+sign*1.80,-.16 if yy<0 else 2.42,2.69),.14,m['wood'])
    for sign in (-1,1):
        # Individual staggered shingles make a readable roof silhouette.
        for a in range(7):
            f=(a+.5)/7;xx=x+sign*f*1.88;zz=3.81-f*1.12
            for b in range(9):
                yy=-.29+b*.35+(a%2)*.025
                ob=box('Teja cerámica',(xx,yy,zz),(.333,.375,.085),m['roof'],.024);ob.rotation_euler.y=sign*.538
    box('Cumbrera',(x,1.11,3.84),(.22,3.21,.13),m['roof'],.045)
    box('Chimenea',(x-.93,1.58,3.49),(.40,.44,1.01),m['stone'],.045)
    box('Sombrero chimenea',(x-.93,1.58,4.02),(.49,.53,.14),m['stone'],.04)
    box('Marco puerta',(x,-.15,.87),(.77,.15,1.33),m['wood'],.05)
    box('Puerta',(x,-.25,.87),(.64,.10,1.16),m['wood'],.033)
    for i in (-1,0,1):box('Tabla puerta',(x+i*.16,-.312,.86),(.018,.018,1.10),m['iron'],.004)
    sphere('Pomo puerta',(x+.23,-.33,.83),(.045,.035,.045),m['brass'])
    for xx in (-1.77,.36):
        box('Marco ventana',(xx,-.19,2.12),(.59,.15,.67),m['wood'],.04)
        box('Vidrio',(xx,-.287,2.12),(.44,.03,.53),m['glass'],.025)
        box('Montante ventana',(xx,-.316,2.12),(.035,.05,.52),m['wood'],.005)
        box('Alféizar',(xx,-.34,1.81),(.74,.25,.10),m['stone'],.02)
    # Waterwheel clearly outside the door footprint, in foreground channel.
    wheel('Rueda hidráulica',(1.29,-.89,1.05),1.02,m['wood'],m['iron'],count,turns=count/fps*.22)
    rod('Eje al molino',(1.29,-.52,1.05),(1.29,.57,1.05),.16,m['iron'])
    box('Soporte rueda',(1.29,.04,.60),(.58,.56,1.06),m['stone'],.05)
    box('Canal madera',(2.74,-.89,1.17),(1.48,.62,.12),m['wood'],.03)
    for yy in (-1.19,-.59):box('Borde canal',(2.74,yy,1.29),(1.48,.075,.22),m['wood'],.022)
    # Pasarela entre orillas, cajas y caminos: activos reutilizables.
    for i in range(13):
        box('Tabla puente',(-2.63,-3.18+i*.205,.28),(.89,.196,.09),m['wood'],.02)
    for xx in (-3.04,-2.22):
        rod('Baranda puente',(xx,-3.23,.77),(xx,-.58,.77),.047,m['wood'])
        for yy in (-3.23,-2.35,-1.46,-.58):rod('Poste puente',(xx,yy,.29),(xx,yy,.78),.04,m['wood'])
    for i in range(8):box('Piedra paso',(-2.59+.20*i,.02+i*.13,.22),(.40,.32,.07),m['path'],.045)
    crate('Caja exterior',(-1.69,.02,.19),.72,(m['wood'],m['iron']))
    actor('mara',(-1.74,-.41,.22),count,shot['action'],facing=math.pi/2 if shot['action']=='walk' else .12,scale=.82,advanced=True,fps=fps,voice_energy=shot.get('voice_energy'))
    # Hills, layered pines and rocks; fixed seed for continuity.
    for i,(xx,yy,sx,sy,sz) in enumerate([(-9,10,6,5,4.1),(5,12,7,5,5),(-2,17,8,6,6.7),(13,19,7,6,5.4)]):
        hill=rock('Colina lejana',(xx,yy,.03),(sx,sy,sz),m['grass'],rng)
        for face in hill.data.polygons:face.use_smooth=True
    for i in range(24):
        xx=rng.uniform(-10,10);yy=rng.uniform(3.1,8)
        if -3<xx<2.8 and yy<4.0:continue
        pine('Pino del valle',(xx,yy,.20),rng.uniform(1.3,3.4),(m['wood'],m['pine'],m['pine2']))
    # Primer término con arbustos, plantas de ribera y cielo de volumen estilizado.
    for i in range(22):
        xx=rng.uniform(-6.9,6.7);yy=rng.uniform(-5,-3.3)
        if abs(xx+2.63)<.65:continue
        h=rng.uniform(.10,.35)
        sphere('Matorral bajo',(xx,yy,.21+h*.3),(h*1.5,h,h*.65),m['pine2'] if i%2 else m['pine'])
        for j in range(3):
            rod('Hierba ribera',(xx+j*.033,yy,.20),(xx+j*.033+.045,yy+.038,.20+h),.009,m['grass'])
    cloud=material('Nube marfil',(.78,.83,.85),.95)
    for xx,yy,zz in ((-9,23,10),(3,26,10.8),(11,25,9.6)):
        for j in range(5):
            r=rng.uniform(.65,1.15);sphere('Nube de valle',(xx+(j-2)*.85,yy,zz+.16*math.sin(j)),(r*1.55,r*.8,r*.43),cloud)
    sun=bpy.data.lights.new('Sol de valle','SUN');sun.energy=2.4;sun.angle=.19;sun.color=(1,.81,.59)
    ob=bpy.data.objects.new('Sol de valle',sun);bpy.context.collection.objects.link(ob);ob.rotation_euler=(.58,-.43,-.65)
    light('Luz relleno','AREA',(-4,-5,6),(.64,.8,1),750,5,(0,0,1.7))
    return {'wide':(-.15,.36,1.64),'detail':(1.29,-.89,1.07),'person':(-1.55,-.41,1.55)}

def interior(shot,count,fps,m):
    scene=bpy.context.scene
    world(scene,(.20,.32,.41),.46)
    box('Suelo taller',(0,0,-.12),(13,12,.23),m['floor'],.04)
    for i in range(-15,16):box('Junta suelo',(i*.34,0,.004),(.012,12,.008),m['wood'],0)
    box('Muro posterior',(0,3.05,3.20),(10,.28,6.40),m['plaster'],.05)
    for q in (-3.5,0,3.5):box('Pilar',(q,2.8,2.50),(.19,.22,5.00),m['wood'],.03)
    for z in (.35,3.37,4.72):box('Viga mural',(0,2.76,z),(10,.22,.19),m['wood'],.03)
    for xx in (-2.1,2.1):
        box('Marco ventana',(xx,2.74,2.40),(1.44,.13,1.37),m['wood'],.05)
        box('Luz exterior',(xx,2.647,2.4),(1.27,.04,1.2),m['glass'],.027)
        box('Montante',(xx,2.61,2.40),(.06,.075,1.20),m['wood'],.008)
        box('Travesaño',(xx,2.61,2.40),(1.27,.075,.07),m['wood'],.008)
    for xx in (-3.55,-1.78,0,1.78,3.55):
        beam('Cabio interior',(xx,2.68,3.55),(xx,-1.6,4.45),.13,m['wood'])
    for xx in (-2.14,2.14):
        box('Estante superior',(xx,2.56,3.63),(1.62,.50,.11),m['wood'],.03)
        for j in range(3):
            crate('Cajón superior',(xx-.48+j*.47,2.43,3.69),.60,(m['wood'],m['iron']))
    box('Techo de tablones',(0,1.30,5.12),(10,4.0,.14),m['wood'],.03)
    # Eje, rueda grande y piñón: representación de paso de movimiento.
    box('Base máquina',(0,.45,.13),(2.75,1.40,.26),m['stone'],.075)
    for xx in (-.71,.73):
        box('Soporte rodamientos',(xx,.95,.90),(.24,.36,1.45),m['wood'],.046)
    rate=count/fps*.22
    x1=-.43;x2=x1+CENTER_DISTANCE
    g1=gear('Engranaje motriz',(x1,.34,1.12),LARGE_PITCH,LARGE_TEETH,.20,m['wood'],count,rate)
    g2=gear('Piñón conducido',(x2,.34,1.12),SMALL_PITCH,SMALL_TEETH,.20,m['brass'],count,-rate*LARGE_TEETH/SMALL_TEETH,SMALL_OFFSET)
    for g,r in ((g1,LARGE_PITCH+ADDENDUM),(g2,SMALL_PITCH+ADDENDUM)):
        for i in range(6):
            a=math.tau*i/6;ob=sphere('Remache mecanismo',(r*.64*math.sin(a),-.13,r*.64*math.cos(a)),(.033,.021,.033),m['iron']);ob.parent=g
        hub=cylinder('Cubo eje',(0,-.15,0),r*.23,.14,m['iron']);hub.rotation_euler.x=math.pi/2;hub.parent=g
    for xx in (x1,x2):rod('Árbol transmisión',(xx,.34,1.12),(xx,1.55,1.12),.09,m['iron'])
    cylinder('Muela de piedra',(0,1.18,.58),.59,.26,m['stone'])
    box('Mesa auxiliar',(-2.45,1.65,.88),(1.35,.68,.14),m['wood'],.05)
    for xx in (-2.95,-1.95):
        for yy in (1.41,1.91):box('Pata mesa',(xx,yy,.43),(.11,.11,.87),m['wood'],.022)
    crate('Caja taller',(2.51,1.56,0),1.18,(m['wood'],m['iron']))
    for i in range(3):
        sphere('Saco de grano',(2.05+i*.27,1.95,.34),(.19,.16,.35),m['cream'])
        sphere('Nudo saco',(2.05+i*.27,1.95,.67),(.09,.09,.09),m['wood'])
    for i in range(5):rod('Herramienta mango',(-2.95+i*.21,1.51,.99),(-2.83+i*.21,1.72,.99),.025,m['iron'])
    box('Cartel técnico',(0,2.70,2.85),(1.65,.065,.36),m['wood'],.04)
    plaque('Título placa','MOLINO DEL VALLE',(0,2.656,2.85),.13,m['cream'])
    actor('mara',(-1.48,-.30,.016),count,shot['action'],facing=-.12,advanced=True,fps=fps,voice_energy=shot.get('voice_energy'))
    actor('elias',(1.43,.02,.016),count,'listen',facing=.13,scale=1.04,advanced=True,fps=fps)
    for xx in (-2.9,2.9):
        rod('Cable lámpara',(xx,.45,3.65),(xx,.45,3.24),.025,m['iron'])
        cone('Pantalla lámpara',(xx,.45,3.20),.23,.10,.22,m['brass'],32)
        sphere('Lámpara',(xx,.45,3.11),(.1,.10,.08),m['lamp'])
        light('Práctica','POINT',(xx,.45,3.07),(1,.62,.28),38,.18)
    light('Ventanas','AREA',(0,2.55,2.6),(.52,.75,1),820,3,(0,-.2,1.25))
    light('Principal','AREA',(-3,-4,4.1),(1,.82,.58),760,4,(0,.2,1.15))
    light('Relleno','AREA',(3,-3,3.1),(.68,.84,1),390,3,(0,0,1.3))
    light('Recorte','AREA',(2,2,3.5),(1,.52,.23),440,2,(0,0,1.4))
    return {'wide':(0,.12,1.42),'detail':(.07,.22,1.14),'person':(-1.49,-.27,1.69)}

def camera(scene,shot,points,count):
    mode=shot['camera'];out=shot['scene']=='watermill'
    if mode=='sweep':key='wide';a,b,lens=((4,-9.6,3.6),(3.35,-9,3.2),50) if out else ((.28,-5.1,.76),(.10,-4.85,.62),42)
    elif mode=='mechanism':key='detail';a,b,lens=((1.8,-3.6,1.45),(1.3,-3.3,.95),51) if out else ((.95,-2.75,.50),(.62,-2.42,.40),49)
    elif mode=='reaction':key='person';a,b,lens=((.34,-2.65,.32),(.16,-2.42,.18),58)
    else:key='detail';a,b,lens=((-.40,-2.15,.76),(.19,-1.92,.58),53)
    target=Vector(points[key]);d=bpy.data.cameras.new('Óptica V2.5');d.lens=lens;d.sensor_fit='HORIZONTAL'
    cam=bpy.data.objects.new('Cámara V2.5 '+mode,d);bpy.context.collection.objects.link(cam);scene.camera=cam
    d.dof.focus_object=empty('Foco narrativo',target)
    for f,offset in ((1,a),(count,b)):
        cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)

def build(shot,count,fps):
    if shot['scene'] in ('lighthouse','lantern_room'):return old_build(shot,count,advanced=True,fps=fps)
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    m=palette();points=(exterior if shot['scene']=='watermill' else interior)(shot,count,fps,m)
    camera(scene,shot,points,count)
    return scene
