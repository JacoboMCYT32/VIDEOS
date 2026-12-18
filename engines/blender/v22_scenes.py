"""V2.2: escenas costeras originales y óptica ilustrativa, reutilizables."""
import math
import random
import bpy
from mathutils import Vector
from mountain_station import material,textured,box,sphere,cone,rod,light,empty
from v22_assets import mesh,ring,cylinder,curve,plaque,rock,ship
from v22_character import actor
from v22_camera import cinematic


def world(scene, color, strength=.55):
    scene.world=bpy.data.worlds.new('Cielo | costa');scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(*color,1);bg.inputs[1].default_value=strength
    scene.view_settings.view_transform='AgX'


def terrain(rng, grass, stone):
    # Volumen de la isla sin una plataforma cúbica: contorno irregular con estratos.
    n=48;levels=[(-.58,2.9),(-.05,2.55),(.21,2.43)]
    verts=[]
    for z,r in levels:
        for i in range(n):
            a=math.tau*i/n;rr=r*(1+.10*math.sin(3*a)+.075*math.cos(5*a))
            verts.append((rr*math.cos(a),.86*rr*math.sin(a),z+.025*math.sin(7*a)))
    faces=[]
    for k in range(2):
        for i in range(n):faces.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
    faces.append(tuple(range(2*n,3*n)))
    o=mesh('Promontorio estratificado',verts,faces,stone);o.data.materials.append(grass);o.data.polygons[-1].material_index=1
    for i in range(38):
        a=i*math.tau/38;r=rng.uniform(2.2,3.1)
        rock('Roca costera',(r*math.cos(a),r*.83*math.sin(a),-.28+rng.uniform(-.05,.15)),
             (rng.uniform(.25,.58),rng.uniform(.20,.50),rng.uniform(.20,.48)),stone,rng)


def lighthouse(shot,count,advanced=False,fps=24):
    rng=random.Random(shot['seed']);scene=bpy.context.scene
    world(scene,(.32,.51,.69),.55)
    ocean=textured('Océano profundo',(.023,.19,.23),.29,5)
    grass=textured('Pasto salino',(.18,.28,.10),.82,24)
    stone=textured('Basalto estratificado',(.15,.17,.18),.86,12)
    sand=textured('Grava cálida',(.45,.34,.20),.85,28)
    white=textured('Mampostería marfil',(.76,.72,.59),.65,20)
    red=textured('Pintura bermellón',(.38,.075,.045),.57,18)
    iron=material('Fundición azul',(.045,.09,.13),.37,.6)
    brass=material('Latón',(.54,.32,.09),.34,.65)
    glass=material('Cristal de linterna',(.32,.61,.72),.20,.18)
    p=glass.node_tree.nodes['Principled BSDF'];p.inputs['Transmission Weight'].default_value=.30
    glow=material('Lámpara ámbar',(1,.65,.23),.25,0,4)
    foam=material('Espuma de mar',(.57,.79,.76),.53)
    ground=box('Mar',(0,6,-.75),(160,160,.18),ocean,0)
    terrain(rng,grass,stone)
    # Sendero de piedras y muretes; los elementos se mantienen entre planos.
    for i in range(9):
        y=-1.92+i*.27
        o=box('Losa de sendero',(-.50+.09*math.sin(i*.5),y,.226),(.68,.24,.06),sand,.055);o.rotation_euler.z=.07*math.sin(i)
    for i in range(56):
        x=rng.uniform(-2.4,2.4);y=rng.uniform(-1.9,1.95)
        if x*x/5.7+y*y/3.4>1 or abs(x+.45)<.48 or (x-.35)**2+(y-.7)**2<1.0:continue
        s=rng.uniform(.035,.11);rock('Piedra entre pasto',(x,y,.24),(s,s*.75,s*.64),stone,rng)
        for j in range(2):
            h=rng.uniform(.10,.23);rod('Hierba costera',(x,y,.23),(x+.06*(j-.5),y+.036,h+.23),.012,grass)
    for j in range(2):
        points=[]
        for i in range(70):
            a=math.tau*i/69;r=3.12+j*.36+.09*math.sin(5*a+j)
            points.append((r*math.cos(a),r*.87*math.sin(a),-.637+.008*math.sin(3*a)))
        curve('Espuma || '+str(j),points,.021,foam)
    # Faro de planta circular: basamento, torre con franjas y junta, linterna y barandilla.
    x,y=.35,.72
    cylinder('Plinto piedra',(x,y,.32),.96,.22,stone)
    cylinder('Zócalo torre',(x,y,.46),.83,.18,iron)
    for i in range(6):
        z=.57+i*.56
        r1=.76-i*.034;r2=r1-.033
        mat=red if i in (2,5) else white
        obj=cone('Tramo torre '+str(i),(x,y,z+.28),r1,r2,.56,mat,64)
        for f in obj.data.polygons:f.use_smooth=len(f.vertices)==4
        ring('Junta moldura',(x,y,z+.02),r1-.006,.017,red if i in (2,5) else white)
    # Puerta de madera y ventanas de piedra; posición frontal.
    wood=textured('Puerta roble',(.20,.09,.041),.69,12)
    box('Marco puerta',(x,y-.74,1.02),(.48,.10,.79),stone,.065)
    box('Puerta',(x,y-.807,1.02),(.37,.046,.67),wood,.04)
    for j in (-1,0,1):box('Tablón puerta',(x+j*.11,y-.836,1.02),(.012,.018,.59),brass,.004)
    sphere('Manija',(x+.115,y-.868,1.01),(.031,.025,.029),brass)
    for i,z in enumerate((1.85,2.75,3.44)):
        ry=y-(.76-((z-.57)/.56)*.034)
        box('Marco ventana '+str(i),(x,ry-.02,z),(.31,.09,.43),iron,.035)
        box('Vidrio ventana '+str(i),(x,ry-.076,z),(.23,.022,.33),glass,.023)
        box('Travesaño '+str(i),(x,ry-.10,z),(.24,.023,.025),iron,.005)
    # Balcón perimetral y remate.
    cylinder('Balcón',(x,y,3.99),.91,.20,iron)
    cylinder('Suelo linterna',(x,y,4.13),.64,.16,red)
    ring('Barandal superior',(x,y,4.46),.88,.025,iron)
    ring('Barandal inferior',(x,y,4.22),.88,.017,iron)
    for i in range(16):
        a=i*math.tau/16
        rod('Poste balcón',(x+.88*math.cos(a),y+.88*math.sin(a),4.04),(x+.88*math.cos(a),y+.88*math.sin(a),4.46),.022,iron)
    # Linterna abierta de paneles tintados, con luz interior visible.
    for i in range(8):
        a=i*math.tau/8;b=(i+1)*math.tau/8
        v=[(x+.56*math.cos(k),y+.56*math.sin(k),z) for z in (4.21,4.98) for k in (a,b)]
        pane=mesh('Panel acristalado',v,[(0,1,3,2)],glass)
        sol=pane.modifiers.new('Grosor','SOLIDIFY');sol.thickness=.012
        rod('Montante linterna',(v[0][0],v[0][1],4.18),(v[0][0],v[0][1],5.04),.028,iron)
    cylinder('Cornisa linterna',(x,y,5.02),.67,.14,iron)
    cone('Cubierta cónica',(x,y,5.32),.70,.04,.57,red,48)
    sphere('Remate',(x,y,5.65),(.07,.07,.08),brass)
    lamp=sphere('Foco de faro',(x,y,4.60),(.23,.23,.31),glow)
    light('Luz faro','POINT',(x,y,4.60),(1,.57,.20),58,.12)
    # Elementos de escala: cercado, escalón, cartel y barco civil.
    for side in (-1,1):
        for i in range(5):
            yy=-1.96+i*.35;xx=-.45+side*.56
            rod('Poste sendero',(xx,yy,.25),(xx,yy,.70),.027,wood)
        for z in (.47,.68):
            rod('Barandal camino',(-.45+side*.56,-1.96,z),(-.45+side*.56,-.56,z),.023,wood)
    for i in range(3):box('Grada entrada',(x,y-.9-i*.11,.29+i*.025),(.59,.28,.10),stone,.035)
    boat=ship('Barca de inspección',(-4.0,2.4,-.58),.7,(red,white,iron,glass))
    for f,t in ((1,0),(count,1)):
        boat.location=(-4+.30*t,2.4+.15*t,-.58+.025*math.sin(t*math.tau));boat.rotation_euler.z=.3+.1*t
        boat.keyframe_insert('location',frame=f);boat.keyframe_insert('rotation_euler',frame=f)
    actor('mara',(-.53,-1.3,.27),count,shot['action'],facing=.10,scale=.86,advanced=advanced,fps=fps,voice_energy=shot.get('voice_energy'))
    for x,y,r in ((-11,17,3.7),(8,21,4.9),(-3,27,5.3)):
        for j in range(4):
            rj=r*rng.uniform(.45,.85)
            rock('Islote horizonte',(x+r*.40*(j-1.5),y+rng.uniform(-.45,.45),-.73),(rj,rj*.44,rj*.13),stone,rng)
    # Olas finas, puntos de brillo y cielo con formas de nube tridimensionales.
    sea_line=material('Crestas suaves',(.30,.58,.58),.47)
    for j in range(47):
        xx=rng.uniform(-14,14);yy=rng.uniform(-4,20)
        if xx*xx+yy*yy<12:continue
        length=rng.uniform(.28,1.3)
        curve('Cresta del mar',[(xx+length*i/8,yy+.035*math.sin(i/8*math.tau+j),-.651) for i in range(9)],.013,sea_line)
    cloud=material('Nube crema',(.78,.83,.84),.95)
    for xx,yy,zz,scale in ((-10,20,8.5,1.1),(4,23,9.5,1.6),(14,28,10.3,1.7),(-1,26,8.1,.8)):
        for j in range(6):
            r=scale*rng.uniform(.55,1.1)
            sphere('Nube costera',(xx+(j-2.5)*scale*.72,yy+rng.uniform(-.4,.4),zz+rng.uniform(-.32,.32)),(r*1.5,r*.7,r*.48),cloud)

    # Sol grande y relleno de cielo: paleta fresca, borde dorado, sombras físicas.
    sun=bpy.data.lights.new('Sol de tarde','SUN');sun.energy=2.5;sun.color=(1,.80,.56);sun.angle=.14
    obj=bpy.data.objects.new('Sol de tarde',sun);bpy.context.collection.objects.link(obj);obj.rotation_euler=(.62,-.36,-.68)
    light('Relleno cielo','AREA',(-5,-5,6),(.59,.78,1),550,5,(0,0,1.8))
    return {"wide":(0,-.05,2.46),"detail":(.35,.72,4.56),"person":(-.50,-1.6,1.55)}


def lens_rotor(center,count,brass,glass,iron,glow):
    x,y,z=center
    cylinder('Pedestal tecnológico',(x,y,z-.42),.54,.80,iron)
    cylinder('Brida pedestal',(x,y,z-.02),.64,.11,brass)
    for i in range(12):
        a=i*math.tau/12;obj=cylinder('Tornillo brida',(x+.55*math.cos(a),y+.55*math.sin(a),z+.045),.023,.04,iron,12)
    rotor=empty('Lente_Rotor',(x,y,z+.045))
    def add(obj):obj.parent=rotor;return obj
    # Modelo óptico radial ilustrativo: anillos y segmentos transparentes.
    for i in range(7):
        h=.11+i*.18;r=.39+.20*math.sin(math.pi*i/6)
        add(ring('Anillo óptico '+str(i),(0,0,h),r,.024,brass,segments=64))
        add(ring('Prisma anular '+str(i),(0,0,h+.065),r-.026,.055,glass,segments=64))
    for i in range(8):
        a=math.tau*i/8
        pts=[((.42+.18*math.sin(math.pi*j/8))*math.cos(a),(.42+.18*math.sin(math.pi*j/8))*math.sin(a),.10+j*.14) for j in range(9)]
        add(curve('Nervio de latón',pts,.018,brass))
    add(cylinder('Aro superior',(0,0,1.24),.38,.056,brass))
    add(sphere('Bombilla ilustrativa',(0,0,.67),(.15,.15,.24),glow))
    add(rod('Eje central',(0,0,0),(0,0,1.24),.032,iron))
    # Marco direccional giratorio, reconocible incluso en un plano corto.
    for a in (0,math.pi):
        add(rod('Brazo rotación',(.26*math.cos(a),.26*math.sin(a),.03),(.69*math.cos(a),.69*math.sin(a),.03),.026,brass))
        add(sphere('Marca rotor',(.67*math.cos(a),.67*math.sin(a),.03),(.043,.043,.036),glow))
    for f,t in ((1,0),(count,1)):
        rotor.rotation_euler.z=.2+t*math.pi*.72;rotor.keyframe_insert('rotation_euler',frame=f)
    light('Lámpara de lente','POINT',(x,y,z+.67),(1,.60,.24),68,.20)
    return rotor


def lantern_room(shot,count,advanced=False,fps=24):
    rng=random.Random(shot['seed']);scene=bpy.context.scene
    world(scene,(.13,.25,.34),.40)
    floor=textured('Madera ahumada',(.22,.105,.043),.63,10)
    plaster=textured('Muro marfil',(.50,.47,.37),.77,18)
    iron=material('Fundición',(.037,.075,.09),.35,.68)
    brass=material('Latón envejecido',(.48,.27,.075),.31,.66)
    glass=material('Prismas de lente',(.27,.57,.66),.26,.05)
    glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.35
    glow=material('Luz lente',(1,.61,.21),.24,0,6)
    paper=material('Papel técnico',(.80,.69,.47),.81)
    ink=material('Tinta',(.035,.07,.08),.7)
    sky=material('Mar desde ventanas',(.23,.43,.57),.36,0,.45)
    box('Piso de tablas',(0,0,-.12),(13,12,.23),floor)
    for i in range(-18,19):
        box('Junta tabla',(i*.32,0,.003),(.011,12,.008),iron,0)
    # Ventanas altas con arquitectura metálica segmentada, mar al fondo.
    box('Antepecho',(0,2.9,.55),(10,.22,1.1),plaster,.045)
    box('Viga superior',(0,2.9,3.44),(10,.22,.33),iron,.035)
    for j in range(5):
        x=-3.8+j*1.9
        box('Cristal vista',(x,3.01,2.18),(1.78,.05,2.18),sky,.03)
        box('Marco lateral',(x-.90,2.84,2.2),(.095,.16,2.38),iron,.02)
        box('Travesaño',(x,2.83,2.12),(1.84,.13,.065),iron,.012)
        box('Parteluz',(x,2.83,2.20),(.046,.12,2.18),iron,.01)
    for x in (-3.8,-1.9,0,1.9,3.8):
        rod('Vigueta techo',(x,2.73,3.60),(0,0,4.43),.065,iron)
    box('Banco técnico',(-2.15,1.52,.84),(2.05,.68,.17),floor,.055)
    for j in (-1,1):
        for y in (1.27,1.78): box('Pata banco',(-2.15+j*.83,y,.39),(.11,.12,.78),iron)
    # Plano original, indicador, herramientas y archivador.
    box('Panel carta marina',(-2.0,2.75,1.82),(1.36,.06,.91),paper,.03)
    for i in range(5):
        z=1.49+i*.13;curve('Curva carta', [(-2.61+j*.115,2.71,z+.055*math.sin(j*.8+i)) for j in range(11)],.006,ink)
    for i in range(4):box('Cuaderno',(-2.58+i*.19,1.47,.97),(.15,.30,.05),paper,.01)
    cylinder('Reloj base',(2.1,2.62,1.77),.19,.075,brass).rotation_euler.x=math.pi/2
    o=cylinder('Esfera reloj',(2.1,2.565,1.77),.158,.025,paper);o.rotation_euler.x=math.pi/2
    for i in range(12):
        a=i*math.tau/12;rod('Marca reloj',(2.1+.131*math.sin(a),2.541,1.77+.131*math.cos(a)),(2.1+.149*math.sin(a),2.541,1.77+.149*math.cos(a)),.006,ink)
    rod('Aguja reloj',(2.1,2.535,1.77),(2.17,2.535,1.85),.009,ink)
    box('Armario herramientas',(2.55,1.83,.68),(1.40,.73,1.35),iron,.07)
    for i in range(3):
        box('Cajón armario',(2.55,1.435,.34+i*.34),(1.25,.055,.27),brass,.025)
        box('Tirador cajón',(2.55,1.382,.34+i*.34),(.22,.06,.036),iron,.012)
    box('Letrero estación',(0,2.75,3.38),(1.85,.06,.22),iron,.035)
    plaque('Nombre estación','ESTACIÓN COSTERA 08',(0,2.707,3.38),.115,paper)
    # Planta de lente: plataforma, pernos, mecanismo móvil y su cableado.
    cylinder('Plataforma lente',(0,.21,.085),.88,.16,iron)
    ring('Aro piso',(0,.21,.168),.81,.025,brass)
    lens_rotor((0,.21,.77),count,brass,glass,iron,glow)
    curve('Cable de alimentación',[(.33,.33,.13),(.82,.90,.035),(1.62,1.39,.036),(2.37,1.62,.20)],.022,iron)
    actor('mara',(-1.13,-.30,.015),count,shot['action'] if advanced or shot['action'] in ('explain','nod','idle') else 'idle',facing=-.12,advanced=advanced,fps=fps,voice_energy=shot.get('voice_energy'))
    actor('elias',(1.19,.10,.015),count,'listen' if advanced else 'nod',facing=.18,scale=1.04,advanced=advanced,fps=fps)
    # Techo, vigas y lámparas prácticas cuelgan a los lados, sin tapar el cuadro.
    box('Techo de la sala',(0,1.25,4.38),(10,6,.15),iron,.035)
    for x in (-2.7,2.7):
        rod('Cable luminaria',(x,.28,4.3),(x,.28,3.65),.027,iron)
        cone('Pantalla luminaria',(x,.28,3.60),.24,.08,.22,brass,32)
        sphere('Luz luminaria',(x,.28,3.52),(.13,.13,.075),glow)
        light('Práctica techo','POINT',(x,.28,3.46),(1,.71,.38),28,.18)
    # Luz motivada por los ventanales y cálido de lámpara sobre las figuras.
    light('Ventanal frío','AREA',(0,2.60,2.8),(.49,.74,1),900,4,(0,-.4,1.4))
    light('Principal cálida','AREA',(-3,-4,4),(1,.82,.57),1050,4,(0,0,1.25))
    light('Relleno','AREA',(3,-3,2.8),(.68,.86,1),470,3,(0,0,1.45))
    light('Recorte','AREA',(2,1.8,3.8),(1,.58,.26),560,2,(0,0,1.4))
    return {"wide":(0,.05,1.58),"detail":(0,.21,1.40),"person":(-1.19,-.25,1.65)}


def build(shot,count,advanced=False,fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    points={'lighthouse':lighthouse,'lantern_room':lantern_room}[shot['scene']](shot,count,advanced,fps)
    cinematic(scene,shot['scene'],shot['camera'],count,points)
    return scene
